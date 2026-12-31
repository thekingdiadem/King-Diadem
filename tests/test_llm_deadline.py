"""ปลายทาง AI ที่ค้างต้องไม่ทำให้คนรอเกินเพดาน — ทั้งแชท วิเคราะห์ภาพ และสร้างภาพ
ใช้เซิร์ฟเวอร์จริงในเครื่องที่ (1) เงียบสนิท (2) ทยอยส่งทีละไบต์ ซึ่ง timeout ของไลบรารีอย่างเดียวหยุดไม่ได้"""
import io
import itertools
import socket
import threading
from types import SimpleNamespace

import pytest

import core.llm_gemini as L
from core import image_gen, llm_deadline
from tests.conftest import REAL_CALL

pytestmark = pytest.mark.skipif(L.types is None, reason="ไม่มี google-genai")
_n = itertools.count()


def _ends(fn):
    """fn ต้องจบเองทั้งที่ปลายทางยังค้างอยู่ (เดิมไม่จบเลย) — ดูว่าจบไหม ไม่จับเวลา เครื่อง CI ช้าแค่ไหนก็ไม่ล้ม
    คืน (ผลลัพธ์, error)"""
    box = {}

    def work():
        L._tls.fallback = False
        try:
            box["out"] = fn()
        except Exception as e:
            box["err"] = e
        box["fallback"] = L._tls.fallback
    t = threading.Thread(target=work, daemon=True)
    t.start()
    t.join(20)
    assert not t.is_alive(), "ยังค้างอยู่ — เพดานเวลาไม่ทำงาน"
    return box


@pytest.fixture(params=["silent", "trickle"])
def hung(request, monkeypatch):
    """client จริงของ google-genai ชี้ไปเซิร์ฟเวอร์ที่รับสายแล้วไม่ยอมตอบให้จบ"""
    monkeypatch.setenv("NO_PROXY", "127.0.0.1")
    monkeypatch.setenv("no_proxy", "127.0.0.1")
    monkeypatch.setattr(llm_deadline, "_MIN_HTTP_S", 1.0)
    srv, stop, conns = socket.socket(), threading.Event(), []
    srv.bind(("127.0.0.1", 0))
    srv.listen(20)

    def feed(c):
        try:
            c.recv(65536)
            if request.param == "trickle":
                c.sendall(b"HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nContent-Length: 9999\r\n\r\n")
                while not stop.wait(0.2):
                    c.sendall(b" ")
        except OSError:
            pass

    def accept():
        while True:
            try:
                c, _ = srv.accept()
            except OSError:
                return
            conns.append(c)
            threading.Thread(target=feed, args=(c,), daemon=True).start()
    threading.Thread(target=accept, daemon=True).start()
    client = L.genai.Client(api_key="x", http_options=L.types.HttpOptions(
        base_url="http://127.0.0.1:%d/" % srv.getsockname()[1]))
    yield SimpleNamespace(client=client, conns=conns)
    stop.set()
    srv.close()
    for c in conns:
        c.close()


def _llm(client, chain=("m1", "m2", "m3"), keys=2):
    llm = L.GeminiLLM.__new__(L.GeminiLLM)
    llm.model, llm._keys, llm.MODEL_FALLBACK_CHAIN = chain[0], ["k"] * keys, list(chain)
    llm.client, llm._rotate_key = client, lambda: None
    return llm


def _ask(llm):
    L._tls.fallback = False
    contents = [L.types.Content(role="user", parts=[L.types.Part.from_text(text=f"ตกงาน {next(_n)}")])]
    return REAL_CALL(llm, "LYLA", contents)


@pytest.fixture(autouse=True)
def _breaker(monkeypatch):
    """วงจรพัก AI เริ่มใหม่ทุกเทสต์ และไม่ค้างไปถึงไฟล์อื่น"""
    monkeypatch.setattr(L, "_ai_down_until", 0.0)
    monkeypatch.setattr(L, "_ai_down_reason", "")
    monkeypatch.setattr(L, "_fail_times", [])


def test_chat_ends_within_the_budget_when_gemini_hangs(hung, monkeypatch):
    monkeypatch.setenv("LLM_CALL_BUDGET_S", "2")
    monkeypatch.setenv("LLM_ATTEMPT_TIMEOUT_S", "0.8")
    box = _ends(lambda: _ask(_llm(hung.client)))
    assert box["out"] and box["fallback"] is True               # คนยังได้คำตอบจากสมการ
    assert len(hung.conns) >= 2                          # base_url ของ client ยังอยู่ และได้ลองรุ่นสำรอง


def test_image_generation_ends_and_reads_as_busy(hung, monkeypatch):
    monkeypatch.setenv("IMAGE_GEN_TIMEOUT_S", "1")
    err = _ends(lambda: image_gen.generate(hung.client, "แมวส้มบนหลังคา"))["err"]
    assert isinstance(err, image_gen.ImageGenError) and err.kind == "busy"


def test_image_analysis_ends_within_the_budget(hung, monkeypatch):
    import app
    from PIL import Image
    monkeypatch.setenv("LLM_CALL_BUDGET_S", "2")
    monkeypatch.setenv("LLM_ATTEMPT_TIMEOUT_S", "0.8")
    monkeypatch.setattr(app, "get_llm", lambda: _llm(hung.client))
    buf = io.BytesIO()
    Image.new("RGB", (8, 8)).save(buf, format="PNG")
    err = _ends(lambda: app._analyze_image_sync(buf.getvalue(), "image/png"))["err"]
    assert "ช้า" in app._friendly_error(str(err))      # บอกว่าเชื่อมต่อช้า ไม่ใช่ข้อความกลางๆ


class _Models:
    def __init__(self, behave):
        self.calls, self.behave, self.models = [], behave, self

    def generate_content(self, model, contents, config):
        self.calls.append(model)
        return self.behave(model, len(self.calls))


FULL = "มีสองทางค่ะ ทางแรกพักก่อนแล้วค่อยคิด ทางที่สองโทรหาคนที่ไว้ใจวันนี้เลย\n\n— LYLA ◈"
OK = SimpleNamespace(text=FULL, candidates=[SimpleNamespace(finish_reason="FinishReason.STOP")])
BUSY = "503 UNAVAILABLE. This model is currently experiencing high demand."


def test_503_goes_straight_to_the_next_model(monkeypatch):
    slept = []
    monkeypatch.setattr(L.time, "sleep", slept.append)

    def behave(model, n):
        if model == "m1":
            raise RuntimeError(BUSY)
        return OK
    c = _Models(behave)
    assert _ask(_llm(c)) == FULL
    assert c.calls == ["m1", "m2"] and not slept


def test_a_short_outage_gets_one_more_round(monkeypatch):
    monkeypatch.setattr(L.time, "sleep", lambda s: None)

    def behave(model, n):
        if n <= 3:
            raise RuntimeError(BUSY)
        return OK
    c = _Models(behave)
    assert _ask(_llm(c)) == FULL and c.calls == ["m1", "m2", "m3", "m1"]


def test_a_long_outage_stops_after_two_rounds(monkeypatch):
    monkeypatch.setattr(L.time, "sleep", lambda s: None)

    def behave(model, n):
        raise RuntimeError(BUSY)
    c = _Models(behave)
    _ask(_llm(c, keys=5))
    assert c.calls == ["m1", "m2", "m3"] * 2 and L._tls.fallback is True


def test_an_answer_that_arrives_late_is_still_counted():
    late, gate = threading.Event(), threading.Event()

    def behave(model, n):
        gate.wait(5)
        return OK
    with pytest.raises(llm_deadline.LLMTimeout):
        llm_deadline.run(lambda c: behave("m", 1), {}, 0.05, on_late=late.set)
    assert not late.is_set()
    gate.set()
    assert late.wait(5)


def test_provider_errors_pass_through_and_bad_settings_use_the_default(monkeypatch):
    def behave(model, n):
        raise ValueError("400 INVALID_ARGUMENT")
    with pytest.raises(ValueError, match="INVALID_ARGUMENT"):
        llm_deadline.run(lambda c: behave("m", 1), {}, 5)
    assert not llm_deadline.is_transient(ValueError("400 INVALID_ARGUMENT: 503 tokens"))
    for bad in ("", "abc", "0", "-3", "nan", "inf"):
        monkeypatch.setenv("LLM_CALL_BUDGET_S", bad)
        assert llm_deadline.budget_s() == 45.0
