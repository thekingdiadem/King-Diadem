"""แบบฟอร์มแจ้งปัญหาบน GitHub — ถูกรูปแบบ เตือนเรื่องข้อมูลส่วนตัว และพาคนที่ไม่ปลอดภัยไปหาเบอร์ฉุกเฉิน"""
import yaml

D = ".github/ISSUE_TEMPLATE/"
FORMS = ["1-missed-message.yml", "2-bug.yml", "3-idea.yml", "4-medical-review.yml"]


def test_forms_are_valid_issue_forms():
    for f in FORMS:
        y = yaml.safe_load(open(D + f, encoding="utf-8"))
        assert y["name"] and y["description"] and isinstance(y["body"], list), f
        assert any(b.get("validations", {}).get("required") for b in y["body"]), f


def test_missed_message_form_warns_about_personal_data():
    s = open(D + "1-missed-message.yml", encoding="utf-8").read()
    assert "ห้ามใส่ชื่อจริง" in s and "identifies a real person" in s


def test_config_sends_emergencies_elsewhere():
    c = yaml.safe_load(open(D + "config.yml", encoding="utf-8"))
    assert c["blank_issues_enabled"] is False
    about = " ".join(l["about"] for l in c["contact_links"])
    assert "1669" in about and "1323" in about and "191" in about
