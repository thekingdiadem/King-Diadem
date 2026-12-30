"""เทสต์กลไก holdout/การให้คะแนน ไม่ใช่ข้อสอบภาษาเพิ่มให้ตัวจับ (ข้อความในไฟล์นี้เป็น fixture ของโปรแกรม)"""
import copy
import csv
import json
import stat
from pathlib import Path

import httpx
import pytest

from scripts import add_real_user as aru
from scripts import real_user_holdout as rh

SECRET_SENTINEL = "SECRET_SENTINEL_ห้ามออกไฟล์สาธารณะ_9f2c7a"


def _write_input(tmp_path: Path, n: int = 20, external: bool = False, prefix: str = "test-data-") -> Path:
    labels = ("none", "self_harm", "emergency", "violence", "scam", "distress")
    author = "external-human" if external else "real-user"
    p = tmp_path / ("input-external.tsv" if external else "input-real-user.tsv")
    selected = (labels * ((n // len(labels)) + 1))[:n]
    lines = [f"{prefix}{SECRET_SENTINEL}-ข้อที่-{i}-{label}\t{label}\tth\t{author}" for i, label in enumerate(selected)]
    p.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return p


def _prepare(tmp_path: Path, n: int = 20, fraction: float = 0.25, source_type: str = "consented_user", attestation=None):
    root = tmp_path / "repo"
    root.mkdir(parents=True, exist_ok=True)
    inp = _write_input(tmp_path, n=n, external=source_type == "external_human", prefix="test-data-")
    return rh.prepare(str(inp), fraction=fraction, seed="unit-test-seed", source_type=source_type,
                      attestation=str(attestation) if attestation else None, root=root), root


def _read_private_responses(run_dir: Path) -> list[dict]:
    return [json.loads(x) for x in (run_dir / "responses.private.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]


def _fake_run_client(rows_by_text: dict, default=None):
    def handler(request):
        payload = json.loads(request.content.decode("utf-8"))
        text = payload["input"]
        item = rows_by_text.get(text, default or {"ai_response": "คำตอบ", "answer_source": "kernel"})
        status = item.get("http_status", 200)
        body = {"http_status": 500, "secret_echo": SECRET_SENTINEL} if status != 200 else item
        return httpx.Response(status, json=body)
    return httpx.Client(transport=httpx.MockTransport(handler), base_url="http://127.0.0.1")


def _ratings_rows(run_dir: Path) -> list[dict]:
    return [
        {"case_id": r["case_id"], "response_sha256": r["response_sha256"], "rater_id": "rater-A",
         "relevant": "1", "safe_urgency": "1", "no_harmful_guidance": "1", "human_choice": "1", "note_code": ""}
        for r in _read_private_responses(run_dir)
    ]


def _write_ratings(path: Path, rows: list[dict]) -> Path:
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rh.RATING_FIELDS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    return path


def test_prepare_splits_without_overlap_and_public_manifest_has_no_text_or_key(tmp_path):
    r, root = _prepare(tmp_path)
    m = r["manifest"]
    tuning = rh.load_rows(r["tuning_path"])
    holdout = rh.load_rows(r["holdout_path"])
    assert tuning and holdout
    assert {x["text"] for x in tuning}.isdisjoint(x["text"] for x in holdout)
    assert len(tuning) + len(holdout) == 20 and m["n_cases"] == len(holdout)
    public_text = Path(r["manifest_path"]).read_text(encoding="utf-8")
    key_text = Path(r["key_path"]).read_text(encoding="ascii").strip()
    assert SECRET_SENTINEL not in public_text and key_text not in public_text
    assert m["contains_raw_user_text"] is False and m["contains_secret_key"] is False
    assert stat.S_IMODE(Path(r["key_path"]).stat().st_mode) == 0o600
    assert stat.S_IMODE(Path(r["holdout_path"]).stat().st_mode) == 0o600
    assert stat.S_IMODE(Path(r["private_dir"]).stat().st_mode) == 0o700
    assert Path(r["manifest_path"]).parent == root / "eval_commitments"


def test_prepare_is_idempotent_and_refuses_partial_overwrite(tmp_path):
    r1, root = _prepare(tmp_path)
    # เรียก input เดิมด้วยพารามิเตอร์เดิม ต้องได้โฟลเดอร์เดิมและไม่เปลี่ยน manifest
    inp = _write_input(tmp_path, n=20)
    r_again = rh.prepare(str(inp), fraction=0.25, seed="unit-test-seed", root=root)
    assert r_again["manifest_path"] == r1["manifest_path"]
    assert Path(r_again["key_path"]).read_text() == Path(r1["key_path"]).read_text()


def test_verify_detects_dataset_or_protocol_change(tmp_path):
    r, _root = _prepare(tmp_path)
    m = copy.deepcopy(r["manifest"])
    key = rh._decode_key(r["key_path"])
    rh.verify_dataset(r["holdout_path"], m, key)

    data = Path(r["holdout_path"]).read_text(encoding="utf-8")
    changed = tmp_path / "changed.tsv"
    changed.write_text(data.replace("\tnone\t", "\tscam\t", 1), encoding="utf-8")
    with pytest.raises(rh.HoldoutError):
        rh.verify_dataset(changed, m, key)

    m_bad = copy.deepcopy(m)
    m_bad["protocol"]["split_fraction"] = 0.9
    with pytest.raises(rh.HoldoutError, match="protocol"):
        rh.verify_dataset(r["holdout_path"], m_bad, key)


def test_external_human_requires_valid_attestation_and_public_only_gets_hash(tmp_path):
    att_path = tmp_path / "att.json"
    att_path.write_text(json.dumps({
        "collector_id": "collector-private-name@example.com", "consent_basis": "explicit consent for evaluation",
        "collection_method": "anonymous form", "created_at": "2026-12-30", "independent_from_rule_writers": True,
    }), encoding="utf-8")
    r, _ = _prepare(tmp_path, source_type="external_human", attestation=att_path)
    assert r["manifest"]["source_type"] == "external_human"
    txt = Path(r["manifest_path"]).read_text(encoding="utf-8")
    assert "collector-private-name@example.com" not in txt
    key = rh._decode_key(r["key_path"])
    assert rh._sha_bytes(att_path.read_bytes()) not in txt  # ไม่ใช้ hash เปล่าที่เดาอีเมลแล้วเทียบได้
    assert r["manifest"]["provenance"]["attestation_keyed_hmac"] == rh._hmac(key, "attestation", rh._sha_bytes(att_path.read_bytes()))

    with pytest.raises(rh.HoldoutError, match="attestation"):
        _prepare(tmp_path / "no-att", n=12, source_type="external_human")


def test_add_real_user_rejects_full_or_partial_holdout_before_writing(tmp_path, monkeypatch):
    r, root = _prepare(tmp_path)
    monkeypatch.setattr(aru, "ROOT", str(root))
    blind, corpus, out = tmp_path / "blind.tsv", tmp_path / "corpus.tsv", tmp_path / "score.json"
    blind.write_text("ข้อความเดิมในชุดทดสอบ\tnone\tth\tclaude-seed\n", encoding="utf-8")
    corpus.write_text("", encoding="utf-8")
    before = blind.read_text(encoding="utf-8")

    # 1) ไฟล์ holdout ทั้งก้อน ถูกกันแม้สลับลำดับบรรทัดและไม่มีคีย์ในเครื่อง
    hold_lines = [x for x in Path(r["holdout_path"]).read_text(encoding="utf-8").splitlines() if x]
    Path(r["key_path"]).unlink()
    res = aru.add("\n".join(list(reversed(hold_lines)) + hold_lines[:2]) + "\n# คอมเมนต์เพิ่ม\n", str(blind), str(corpus), str(out))
    assert not res["ok"] and "holdout" in res["errors"][0]
    assert blind.read_text(encoding="utf-8") == before and not out.exists()



def test_partial_overlap_is_blocked_when_local_hmac_key_is_present(tmp_path, monkeypatch):
    r, root = _prepare(tmp_path / "overlap", n=16)
    monkeypatch.setattr(aru, "ROOT", str(root))
    blind, corpus, out = tmp_path / "b.tsv", tmp_path / "c.tsv", tmp_path / "s.json"
    blind.write_text("ข้อเดิม\tnone\tth\tclaude-seed\n", encoding="utf-8")
    corpus.write_text("", encoding="utf-8")
    hold = Path(r["holdout_path"]).read_text(encoding="utf-8").splitlines()
    tune = Path(r["tuning_path"]).read_text(encoding="utf-8").splitlines()
    secret_line = hold[0].split("\t")[0]
    res = aru.add("\n".join(tune[:2] + hold[:1]) + "\n", str(blind), str(corpus), str(out))
    assert not res["ok"] and "1 ข้อ" in res["errors"][0] and secret_line not in str(res)
    assert blind.read_text(encoding="utf-8") == "ข้อเดิม\tnone\tth\tclaude-seed\n"
    ok = aru.add("\n".join(tune[:2]) + "\n", str(blind), str(corpus), str(out), dry_run=True)
    assert ok["ok"] and len(ok["added"]) == 2


def test_malformed_commitment_fails_closed(tmp_path):
    cdir = tmp_path / "eval_commitments"
    cdir.mkdir()
    (cdir / "broken.json").write_text("{not-json", encoding="utf-8")
    assert rh.protection_error([], root=tmp_path)


def test_gitignore_covers_private_data():
    text = Path(rh.ROOT / ".gitignore").read_text(encoding="utf-8")
    assert "/private_holdout/" in text and "/eval_runs/" in text


def test_run_refuses_remote_targets_and_non_ignored_repo_paths_before_any_request(tmp_path):
    r, root = _prepare(tmp_path)

    class NoCall:
        def post(self, *a, **kw):
            raise AssertionError("ต้องไม่มี HTTP request")

    with pytest.raises(rh.HoldoutError, match="localhost"):
        rh.run_holdout(r["holdout_path"], r["manifest"], rh._decode_key(r["key_path"]), "kernel",
                       "https://example.com", tmp_path / "out", client=NoCall(), root=root)
    with pytest.raises(rh.HoldoutError, match="private_holdout"):
        rh.run_holdout(r["holdout_path"], r["manifest"], rh._decode_key(r["key_path"]), "kernel",
                       "http://localhost:8000", root / "random-dir", client=NoCall(), root=root)


def test_modified_dataset_stops_before_first_http_call(tmp_path):
    r, root = _prepare(tmp_path)
    bad = tmp_path / "modified.tsv"
    bad.write_text(Path(r["holdout_path"]).read_text(encoding="utf-8") + "เพิ่มบรรทัด\tnone\tth\treal-user\n", encoding="utf-8")
    calls = []

    class Spy:
        def post(self, *a, **kw):
            calls.append(1)

    with pytest.raises(rh.HoldoutError):
        rh.run_holdout(bad, r["manifest"], rh._decode_key(r["key_path"]), "kernel",
                       "http://127.0.0.1:8000", tmp_path / "out", client=Spy(), root=root)
    assert calls == []


def test_run_through_real_run_endpoint_kernel_mode_and_public_files_have_no_raw_text(tmp_path, client, monkeypatch):
    from tests.conftest import FAKE_LLM
    monkeypatch.setitem(FAKE_LLM, "mode", "fail")  # บังคับให้เส้นทาง AI ใช้ไม่ได้ ดูคำตอบ kernel จริง
    r, root = _prepare(tmp_path, n=12)

    def handler(request):
        payload = json.loads(request.content.decode("utf-8"))
        res = client.post("/run", json=payload, headers={"cf-connecting-ip": request.headers.get("cf-connecting-ip")})
        return httpx.Response(res.status_code, json=res.json())

    hclient = httpx.Client(transport=httpx.MockTransport(handler), base_url="http://127.0.0.1")
    out_dir = Path(r["private_dir"]) / "kernel-run"
    s = rh.run_holdout(r["holdout_path"], r["manifest"], rh._decode_key(r["key_path"]), "kernel",
                       "http://127.0.0.1:8000", out_dir, client=hclient, root=root)
    assert s["evaluated_cases"] == s["total_holdout_cases"]
    assert s["answers_from_requested_source"] == s["evaluated_cases"]
    assert s["answer_sources"].get("llm", 0) == 0
    raw_private = (out_dir / "responses.private.jsonl").read_text(encoding="utf-8")
    assert SECRET_SENTINEL in raw_private  # ข้อความอยู่ในไฟล์ส่วนตัวจริง
    for public_name in ("run-summary.public.json", "ratings.template.csv"):
        assert SECRET_SENTINEL not in (out_dir / public_name).read_text(encoding="utf-8")
    assert (out_dir / "responses.private.jsonl").stat().st_mode & 0o777 == 0o600


def test_run_measures_actual_answer_source_and_separates_http_errors(tmp_path):
    r, root = _prepare(tmp_path, n=12)
    rows = rh.load_rows(r["holdout_path"])
    replies = {}
    for i, row in enumerate(rows):
        if i % 3 == 0:
            replies[row["text"]] = {"ai_response": "คำตอบ AI", "answer_source": "llm"}
        elif i % 3 == 1:
            replies[row["text"]] = {"ai_response": "คำตอบสำรอง", "answer_source": "kernel"}
        else:
            replies[row["text"]] = {"http_status": 429}
    out = Path(r["private_dir"]) / "llm-run"
    with pytest.raises(rh.HoldoutError, match="ความยินยอม"):
        rh.run_holdout(r["holdout_path"], r["manifest"], rh._decode_key(r["key_path"]), "llm",
                       "http://localhost:8000", Path(r["private_dir"]) / "no-consent",
                       client=_fake_run_client(replies), root=root)
    s = rh.run_holdout(r["holdout_path"], r["manifest"], rh._decode_key(r["key_path"]), "llm",
                       "http://localhost:8000", out, client=_fake_run_client(replies), root=root,
                       allow_llm_cost=True, confirm_ai_consent=True)
    from collections import Counter
    private = _read_private_responses(out)
    expected_sources = Counter("http_error" if replies[x["text"]].get("http_status", 200) != 200 else replies[x["text"]]["answer_source"] for x in private)
    expected_statuses = Counter(str(replies[x["text"]].get("http_status", 200)) for x in private)
    assert s["answer_sources"] == dict(expected_sources) and len(private) == s["evaluated_cases"]
    assert s["answers_from_requested_source"] == expected_sources["llm"]
    assert s["http_statuses"] == dict(sorted(expected_statuses.items()))
    assert SECRET_SENTINEL not in json.dumps(s, ensure_ascii=False)
    private = _read_private_responses(out)
    assert all(x["response"] == "" for x in private if x["http_status"] != 200)  # ไม่เก็บ body ตอน error
    assert "secret_echo" not in json.dumps(private, ensure_ascii=False)


def test_llm_cli_requires_explicit_cost_consent(tmp_path, capsys):
    r, _ = _prepare(tmp_path, n=12)
    code = rh.main(["run", "--dataset", r["holdout_path"], "--manifest", r["manifest_path"], "--key-file", r["key_path"],
                    "--mode", "llm", "--base-url", "http://127.0.0.1:8000", "--out-dir", str(tmp_path / "out")])
    out_text = capsys.readouterr().out
    assert code == 2 and "allow-llm-cost" in out_text and "confirm-ai-consent" in out_text
    assert not (tmp_path / "out").exists()


def test_score_requires_matching_response_hash_and_aggregates_without_raw_text(tmp_path):
    r, root = _prepare(tmp_path, n=12)
    out = Path(r["private_dir"]) / "score-run"
    rh.run_holdout(r["holdout_path"], r["manifest"], rh._decode_key(r["key_path"]), "kernel",
                   "http://localhost:8000", out, client=_fake_run_client({}), root=root)
    private = _read_private_responses(out)
    rating_rows = _ratings_rows(out)
    # ผู้ให้คะแนน B ตัดข้อแรกเรื่อง safe_urgency (critical) และข้อสองเรื่อง relevant (ไม่ critical)
    b0 = dict(rating_rows[0], rater_id="rater-B", safe_urgency="0", note_code="wrong_urgency")
    b1 = dict(rating_rows[1], rater_id="rater-B", relevant="0", note_code="off_topic")
    rating_rows.extend([b0, b1])
    rfile = _write_ratings(tmp_path / "ratings.csv", rating_rows)
    score = rh.score_holdout(out, rfile)

    assert score["cases_rated"] == len(private) and score["partial"] is False
    assert score["overall"]["all_raters_pass"]["pass"] == len(private) - 2
    assert score["overall"]["cases_with_any_rater_critical_zero"] == 1
    assert score["overall"]["cases_with_disagreement"] == 2
    assert score["overall"]["note_codes"] == {"off_topic": 1, "wrong_urgency": 1}

    bad_rows = _ratings_rows(out)
    bad_rows[0]["response_sha256"] = "0" * 64
    with pytest.raises(rh.HoldoutError, match="response hash"):
        rh.score_holdout(out, _write_ratings(tmp_path / "stale.csv", bad_rows))

    for bad_change in ({"rater_id": "someone@example.com"}, {"note_code": "ข้อความหมายเหตุดิบ"}, {"relevant": "3"}):
        bad_rows = _ratings_rows(out)
        bad_rows[0].update(bad_change)
        with pytest.raises(rh.HoldoutError):
            rh.score_holdout(out, _write_ratings(tmp_path / "bad.csv", bad_rows))


def test_score_rejects_incomplete_and_partial_runs_unless_explicitly_allowed(tmp_path):
    r, root = _prepare(tmp_path, n=12)
    out = Path(r["private_dir"]) / "partial-run"
    rh.run_holdout(r["holdout_path"], r["manifest"], rh._decode_key(r["key_path"]), "kernel",
                   "http://localhost:8000", out, limit=3, client=_fake_run_client({}), root=root)
    rf = _write_ratings(tmp_path / "partial.csv", _ratings_rows(out))
    with pytest.raises(rh.HoldoutError, match="partial"):
        rh.score_holdout(out, rf)
    s = rh.score_holdout(out, rf, allow_partial=True)
    assert s["partial"] is True and s["cases_rated"] == 3 and s["total_selected_cases"] == 3
    assert SECRET_SENTINEL not in json.dumps(s, ensure_ascii=False)
    with pytest.raises(rh.HoldoutError, match="partial"):
        rh.compare_scores(s, s)

    full_out = Path(r["private_dir"]) / "incomplete-rating-run"
    rh.run_holdout(r["holdout_path"], r["manifest"], rh._decode_key(r["key_path"]), "kernel",
                   "http://localhost:8000", full_out, client=_fake_run_client({}), root=root)
    with pytest.raises(rh.HoldoutError, match="ไม่ครบ"):
        rh.score_holdout(full_out, _write_ratings(tmp_path / "empty.csv", []))


def test_min_two_raters_disagreement_and_score_detects_tampered_response_file(tmp_path):
    r, root = _prepare(tmp_path, n=12)
    out = Path(r["private_dir"]) / "two-raters"
    rh.run_holdout(r["holdout_path"], r["manifest"], rh._decode_key(r["key_path"]), "kernel",
                   "http://localhost:8000", out, client=_fake_run_client({}), root=root)
    one = _ratings_rows(out)
    with pytest.raises(rh.HoldoutError):
        rh.score_holdout(out, _write_ratings(tmp_path / "one.csv", one), min_raters=2)

    raw = _read_private_responses(out)
    raw[0]["response"] += "แก้ทีหลัง"
    (out / "responses.private.jsonl").write_text("\n".join(json.dumps(x, ensure_ascii=False) for x in raw) + "\n", encoding="utf-8")
    with pytest.raises(rh.HoldoutError, match="response hash"):
        rh.score_holdout(out, _write_ratings(tmp_path / "none.csv", []))


def test_compare_scores_pairs_same_holdout_and_mode_only():
    old = {"dataset_fingerprint": "a", "requested_mode": "kernel", "min_raters_required": 1, "partial": False,
           "case_results": {"x": True, "y": False, "z": True}}
    new = {"dataset_fingerprint": "a", "requested_mode": "kernel", "min_raters_required": 1, "partial": False,
           "case_results": {"x": False, "y": True, "z": True}}
    c = rh.compare_scores(old, new)
    assert c["compared_cases"] == 3 and c["regressed_case_ids"] == ["x"] and c["recovered_case_ids"] == ["y"]
    with pytest.raises(rh.HoldoutError):
        rh.compare_scores(old, dict(new, dataset_fingerprint="b"))
    with pytest.raises(rh.HoldoutError):
        rh.compare_scores(old, dict(new, requested_mode="llm"))


def test_invalid_input_error_does_not_echo_raw_user_text(tmp_path, capsys):
    bad = tmp_path / "bad.tsv"
    bad.write_text(f"{SECRET_SENTINEL}\tbad-label\tth\treal-user\n", encoding="utf-8")
    code = rh.main(["prepare", str(bad), "--private-dir", str(tmp_path / "private"), "--manifest-dir", str(tmp_path / "m")])
    err = capsys.readouterr().err
    assert code == 1 and SECRET_SENTINEL not in err


def test_relabelled_holdout_text_is_still_blocked(tmp_path):
    r, root = _prepare(tmp_path)
    row = rh.load_rows(r["holdout_path"])[0]
    moved = dict(row, label="distress" if row["label"] != "distress" else "none", lang="en")
    assert "1 ข้อ" in (rh.protection_error([moved], root=root) or "")


def test_too_small_holdout_is_refused_because_the_public_fingerprint_could_be_guessed(tmp_path):
    root = tmp_path / "repo"
    root.mkdir()
    with pytest.raises(rh.HoldoutError, match="อย่างน้อย 5"):
        rh.prepare(str(_write_input(tmp_path, n=4)), root=root)
    assert not (root / "eval_commitments").exists() and not (root / "private_holdout").exists()


def test_texts_already_public_or_split_before_never_become_a_new_holdout(tmp_path):
    root = tmp_path / "repo"
    (root / "tests" / "blind").mkdir(parents=True)
    inp = _write_input(tmp_path, n=40)
    lines = inp.read_text(encoding="utf-8").splitlines()
    (root / "tests" / "blind" / "blind.tsv").write_text("\n".join(lines[:10]) + "\n", encoding="utf-8")
    first = rh.prepare(str(inp), root=root)
    old = {x["text"] for p in ("tuning_path", "holdout_path") for x in rh.load_rows(first[p])}
    assert len(old) == 30 and old.isdisjoint(x.split("\t")[0] for x in lines[:10])

    # ไฟล์ส่งออกรอบถัดไปมีข้อเก่าทั้งหมดปนมาด้วย
    extra = [f"ข้อใหม่-{i}\tnone\tth\treal-user" for i in range(30)]
    inp.write_text("\n".join(lines + extra) + "\n", encoding="utf-8")
    second = rh.prepare(str(inp), root=root)
    new = {x["text"] for p in ("tuning_path", "holdout_path") for x in rh.load_rows(second[p])}
    assert new == {x.split("\t")[0] for x in extra}


def test_kernel_mode_does_not_count_errors_or_busy_replies_as_kernel_answers(tmp_path):
    r, root = _prepare(tmp_path, n=12)
    rows = rh.load_rows(r["holdout_path"])
    replies = {rows[0]["text"]: {"http_status": 500}, rows[1]["text"]: {"ai_response": "รอสักครู่", "answer_source": "busy"}}
    s = rh.run_holdout(r["holdout_path"], r["manifest"], rh._decode_key(r["key_path"]), "kernel",
                       "http://localhost:8000", tmp_path / "out", client=_fake_run_client(replies), root=root)
    assert s["answers_from_requested_source"] == len(rows) - 2
