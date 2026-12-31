"""คำบนปุ่มและทางเข้าที่คนมาใหม่เข้าใจ (1 ม.ค. 2570)

พี่คิง: "ไม่ต้องทำฟีเจอร์ใหม่แล้ว แต่อยากทำให้ทุกอย่างมันใช้งานง่ายขึ้นสำหรับมนุษย์"
เดิมหน้าแรกไม่บอกว่าตรวจสัญญาหรือช่วยเรื่องสัตว์หายได้ ปุ่ม จักรวาล · ระบบ · DriftZero ไม่บอกว่ากดแล้วได้อะไร
และหน้าที่คนใช้ตอนตกใจ (ไม่ปลอดภัย · โดนแอบถ่าย · สัตว์หาย) ไม่อยู่ในแท็บเครื่องมือ
"""
import re

from tests._front import front_page

PAGE = front_page()


def _part(a, b):
    return PAGE[PAGE.index(a):PAGE.index(b, PAGE.index(a))]


def test_home_says_what_you_can_do_here():
    do = _part('<nav class="st-do"', "</nav>")
    assert re.findall(r'<a href="([^"]+)"', do) == ["/power", "/?tab=tools#card-meet", "/lost"]
    for th in ("ตรวจสัญญาก่อนเซ็น", "เช็กแชทว่าโดนหลอกไหม", "สัตว์เลี้ยงหาย"):
        assert f"<span>{th}</span>" in do, th
    assert re.search(r"\.st-do a\{[^}]*min-height:58px", PAGE)                # แตะง่ายบนมือถือ


def test_scam_chat_link_lands_on_the_box():
    assert "location.hash === '#card-meet'" in PAGE and "meet.scrollIntoView" in PAGE
    tools = _part('id="view-tools"', 'id="view-system"')
    assert tools.index('id="card-guides"') < tools.index('id="card-meet"') < tools.index('id="card-sim"')
    assert "<h2>เช็กแชทว่าโดนหลอกไหม</h2>" in tools


def test_tab_names_say_what_is_inside():
    for box in (_part('<nav class="nav">', "</nav>"), _part('<nav id="tabbar"', "</nav>")):
        for th in ("ปรึกษา", "เรื่องของฉัน", "เครื่องมือ", "เบื้องหลัง"):
            assert th in box, th
        assert "จักรวาล" not in box
    assert "universe:'เรื่องของฉัน'" in PAGE and "system:'เบื้องหลัง'" in PAGE      # ชื่อบนหัวหน้าตรงกับแท็บ
    assert '>◎ ตรวจแผน</button>' in PAGE and ">◎ DriftZero</button>" not in PAGE


def test_panic_pages_come_first_in_tools():
    tiles = re.findall(r'<a class="tool-tile" href="(/[^"]*)">', PAGE)
    assert tiles[:4] == ["/safe", "/filmed", "/lost", "/power"]
