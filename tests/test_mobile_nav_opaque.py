"""มือถือ: เมนูข้าง (☰) และแถบแท็บล่างต้องทึบ

เจ้าของโปรเจกต์ส่งภาพจากมือถือมา: เปิดเมนูข้างแล้วข้อความแชทข้างหลังโผล่ทะลุมาซ้อนกับเมนู
และแถบแท็บล่าง (ปรึกษา · จักรวาล · เครื่องมือ · ระบบ) มีสูตรและปุ่มข้างหลังโผล่ทะลุซ้อนกับชื่อแท็บ
สาเหตุคือพื้นเป็นกระจกโปร่ง (rgba) ที่หวังพึ่งเบลอ พอเครื่องปิดเบลอ (kd-lite) ตัวหนังสือข้างหลังก็โผล่
เทสต์นี้กันไม่ให้ใครเผลอกลับไปใช้พื้นโปร่งอีก
"""
import re
from pathlib import Path

CSS = (Path(__file__).resolve().parent.parent / "static" / "app.css").read_text(encoding="utf-8")
MARK = "มือถือ: เมนูข้าง (☰) และแถบแท็บล่างต้องทึบ"


def _block():
    assert MARK in CSS, "ต้องมีบล็อกพื้นทึบของเมนูมือถือใน static/app.css"
    return CSS[CSS.index(MARK):]


def _rule(block, selector):
    m = re.search(re.escape(selector) + r"\{([^}]*)\}", block)
    assert m, selector
    return m.group(1)


def _last_layer(background):
    # ชั้นสุดท้ายของ background คือชั้นล่างสุด = พื้นจริงที่บังของข้างหลัง
    depth, parts, cur = 0, [], ""
    for ch in background:
        depth += ch == "("
        depth -= ch == ")"
        if ch == "," and depth == 0:
            parts.append(cur)
            cur = ""
        else:
            cur += ch
    parts.append(cur)
    return parts[-1]


def test_midnight_is_solid():
    # --bg คือพื้นทึบที่วางไว้ใต้กระจก ต้องเป็นสีทึบ ไม่ใช่ rgba
    assert re.search(r"--bg:#[0-9a-fA-F]{6};", CSS)


def test_mobile_drawer_has_opaque_base():
    rule = _rule(_block(), "html:root body #sidebar")
    base = _last_layer(rule.split("background:", 1)[1].split(";", 1)[0])
    assert base.strip() == "var(--bg)", base


def test_mobile_tabbar_is_opaque():
    rule = _rule(_block(), "html:root body #tabbar")
    base = _last_layer(rule.split("background:", 1)[1].split(";", 1)[0])
    assert base.strip() == "var(--bg)", base


def test_light_themes_keep_solid_paper_for_menus():
    rule = _rule(_block(), ':is(#tabbar,#sidebar)')
    assert "var(--paper)" in rule and "rgba" not in rule, rule


def test_opaque_block_comes_after_glass_rules():
    # ต้องเป็นกฎพื้นตัวท้ายสุดของทั้งสองชิ้น ไม่งั้นกฎกระจกที่อยู่ทีหลังจะทับกลับเป็นโปร่ง
    start = CSS.index(MARK)
    for sel in ("#sidebar", "#tabbar"):
        hits = [m.start() for m in re.finditer(re.escape(sel) + r"[^{}]*\{[^}]*background", CSS)]
        assert hits and max(hits) > start, sel


def test_pages_scroll_clear_of_tabbar():
    # เนื้อหาหน้าเครื่องมือ/ระบบต้องเลื่อนพ้นแถบล่างได้: เว้นที่ด้านล่าง ≥ ความสูงแถบ
    m = re.search(r"@media \(max-width:899px\)\{ \.pad\{padding:[^}]*calc\(var\(--tab-h\) \+ (\d+)px", CSS)
    assert m and int(m.group(1)) >= 16
