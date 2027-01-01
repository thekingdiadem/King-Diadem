"""หน้าที่ย้ายไป core/simple_pages.py ต้องเปิดได้ที่ URL เดิม และ app.py ไม่ประกาศซ้ำ"""
import pytest

PAGES = {"/learn": "learn.html", "/safe": "safe.html", "/care": "care.html", "/filmed": "filmed.html", "/lost": "lost.html", "/sky": "sky.html", "/equations": "equations.html",
         "/saturn": "black_saturn.html", "/universe": "king_diadem_universe.html", "/proof": "proof.html", "/power": "power.html", "/lock": "lock.html"}


@pytest.mark.parametrize("url,name", PAGES.items())
def test_page_served_at_same_url(client, url, name):
    r = client.get(url)
    assert r.status_code == 200
    assert r.text == open(f"static/{name}", encoding="utf-8").read()


def test_app_py_no_longer_declares_them():
    src = open("app.py", encoding="utf-8").read()
    for url in PAGES:
        assert f'@app.get("{url}")' not in src
