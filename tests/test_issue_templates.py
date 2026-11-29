"""แบบฟอร์มแจ้งปัญหาบน GitHub — มีหัวข้อครบ เตือนเรื่องข้อมูลส่วนตัว และพาคนที่ไม่ปลอดภัยไปหาเบอร์ฉุกเฉิน
(ตรวจเป็นข้อความ ไม่ใช้ PyYAML — CI ไม่ได้ติดตั้ง และไม่อยากเพิ่ม dependency เพื่อเทสต์ข้อเดียว)"""
import re

D = ".github/ISSUE_TEMPLATE/"
FORMS = ["1-missed-message.yml", "2-bug.yml", "3-idea.yml", "4-medical-review.yml"]


def _read(f):
    return open(D + f, encoding="utf-8").read()


def test_forms_have_required_issue_form_keys():
    for f in FORMS:
        s = _read(f)
        assert "\t" not in s, f                                          # YAML ห้ามใช้แท็บ
        for key in ("name:", "description:", "body:"):
            assert re.search(r"^" + key, s, re.M), (f, key)
        assert "required: true" in s, f


def test_missed_message_form_warns_about_personal_data():
    s = _read("1-missed-message.yml")
    assert "ห้ามใส่ชื่อจริง" in s and "identifies a real person" in s


def test_config_sends_emergencies_elsewhere():
    c = _read("config.yml")
    assert re.search(r"^blank_issues_enabled: false$", c, re.M)
    assert "1669" in c and "1323" in c and "191" in c
