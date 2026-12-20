"""เข้าเว็บแล้วเห็นลูกโลกก่อน (เจ้าของโปรเจกต์ขอ) — ฉากตรา K ที่เคยขึ้นบังก่อนถูกเอาออก
เหลือฉากเปิดของลูกโลก (html.opening: จอดำเปิดออก กล้องเลื่อนเข้าหาโลก) ที่ยังข้ามได้ทันทีและเล่นครั้งเดียวต่อแท็บ"""
from tests._front import front_page

PAGE = front_page()


def test_no_crest_splash_before_the_globe():
    head = PAGE[:PAGE.index("</head>")]
    assert "classList.add('kd-intro')" not in head
    assert '<div id="kd-intro"' not in PAGE
    assert "lsSet('kd-intro', '1');" not in PAGE


def test_globe_opening_scene_still_plays_and_can_be_skipped():
    head = PAGE[:PAGE.index("</head>")]
    assert "d.classList.add('opening');" in head and "sessionStorage.setItem('kd_opened', '1');" in head
    assert "prefers-reduced-motion: reduce" in head
    assert "addEventListener('pointerdown', end, { once:true, capture:true });" in head
    # ไม่ขยาย canvas เต็มจอระหว่างเปิดเรื่องแล้ว — ภาพที่ถูกยืดจะนุ่ม ลูกโลกโผล่ผ่านม่านที่ค่อยจางแทน
    assert "kd-dolly" not in PAGE and "html.opening #lb{" in PAGE
