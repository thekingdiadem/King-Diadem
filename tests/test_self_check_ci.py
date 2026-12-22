"""ตัวตรวจกลางคืน (.github/workflows/self-check.yml) ต้องตรวจจนจบและแจ้งได้จริง

25 พ.ย. – 21 ธ.ค. 2569 มันถูกตัดจบที่ 25 นาทีทุกคืน เพราะมีสำเนาคำสั่งเทสต์ของตัวเองที่ไม่ได้แบ่งเครื่องตาม tests.yml
ขั้นตรวจช่องโหว่เลยไม่ได้รัน และขั้นแจ้งเตือนก็เงียบ เพราะ "หมดเวลา" นับเป็น cancelled ไม่ใช่ failure
(อ่านเป็นข้อความธรรมดา ไม่ใช้ yaml เพราะเครื่อง CI ไม่ได้ติดตั้งไว้)"""
from pathlib import Path

FLOWS = Path(__file__).resolve().parent.parent / ".github" / "workflows"
NIGHT = (FLOWS / "self-check.yml").read_text(encoding="utf-8")
CI = (FLOWS / "tests.yml").read_text(encoding="utf-8")


def test_nightly_reuses_the_parallel_ci_instead_of_its_own_copy():
    assert "uses: ./.github/workflows/tests.yml" in NIGHT and "\n  workflow_call:" in CI
    for own_copy in ("-m pytest", "sweep_all.py", "pip-audit"):
        assert own_copy not in NIGHT, own_copy


def test_nightly_and_push_runs_do_not_cancel_each_other():
    assert "group: tests-${{ github.workflow }}-${{ github.ref }}" in CI


def test_alert_waits_for_every_job_and_also_fires_on_timeout():
    jobs = [ln.strip(" :\n") for ln in NIGHT.split("\njobs:\n", 1)[1].splitlines()
            if ln.startswith("  ") and ln[2:3].isalpha() and ln.rstrip().endswith(":")]
    alert = NIGHT.split("\n  alert:\n", 1)[1]
    assert f"needs: [{', '.join(j for j in jobs if j != 'alert')}]" in alert
    assert "always()" in alert and "'failure'" in alert and "'cancelled'" in alert
    assert "issues.create(" in alert and "issues: write" in NIGHT
