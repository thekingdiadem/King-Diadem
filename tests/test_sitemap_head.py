"""robots.txt · sitemap.xml ต้องตอบ HEAD ได้ (เดิม 405) และ sitemap ต้องเป็น XML ที่อ่านได้"""
import xml.dom.minidom as M


def test_robots_and_sitemap_answer_head(client):
    for p in ("/robots.txt", "/sitemap.xml"):
        assert client.head(p).status_code == 200, p


def test_sitemap_is_valid_xml_with_pages(client):
    r = client.get("/sitemap.xml")
    assert r.status_code == 200 and r.headers["content-type"].startswith("application/xml")
    locs = M.parseString(r.content).getElementsByTagName("loc")
    assert len(locs) >= 20
