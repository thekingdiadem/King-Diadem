"""เมนูกลางแบบไม่รก (22 ธ.ค. 2569) — เห็นน้อยลง แต่ไม่มีหน้าไหนหาย

พี่คิงบอกว่าแต่ละปุ่มเรียบง่าย แต่พอขึ้นมาพร้อมกัน 23 กล่อง คนมองว่าซับซ้อนทั้งที่ยังไม่ได้อ่าน
ตอนนี้เปิดเมนูแล้วเห็น ปุ่มแดงฉุกเฉิน → 5 หน้าที่ขึ้นมาก่อน (FIRST) → 3 หมวดที่แตะแล้วกางออก
เทสต์นี้เปิดเมนูจริงใน node (DOM จำลองเล็กๆ) แล้วตรวจว่า:
  1. ทุกหน้าที่เคยอยู่ในเมนูเดิมยังอยู่ครบ และขึ้นที่เดียว ไม่ซ้ำ
  2. ปุ่มฉุกเฉินมาก่อนทุกอย่าง
  3. หมวดปิดไว้ก่อน กางได้ทีละหมวด และหมวดของหน้าที่เปิดอยู่กางรอไว้"""
import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
NAV = (ROOT / "static" / "kd_nav.js").read_text(encoding="utf-8")
needs_node = pytest.mark.skipif(not shutil.which("node"), reason="ต้องมี node")

# ทุกลิงก์ในเมนูก่อนจัดใหม่ (commit 6ea2e8e) — ห้ามหายแม้แต่หน้าเดียว ถ้าจะเอาหน้าไหนออกจริงๆ ให้พี่คิงตกลงก่อน
BEFORE = {
    "/safe", "/", "/ask", "/filmed", "/lost",
    "/?tab=universe", "/universe", "/saturn", "/sky", "/static/planets.html",
    "/?tab=tools", "/nearby", "/survival", "/kidney", "/pregnancy", "/learn",
    "/?tab=system", "/care", "/circuit", "/proof", "/architecture", "/equations", "/guide", "/letter", "/give",
    "/support", "/wallet", "/privacy", "/terms", "/refund",
}

_DOM = r"""
function E(tag){this.tag=tag;this.kids=[];this.at={};this.on={};this.hidden=false;this.className='';this._t='';this.style={};
  this.style.setProperty=function(){};var c=this;this.classList={add:function(x){c.className+=' '+x;}};}
E.prototype={appendChild:function(k){this.kids.push(k);k.parent=this;return k;},insertBefore:function(k){this.kids.unshift(k);k.parent=this;return k;},get firstChild(){return this.kids[0]||null;},
  setAttribute:function(k,v){this.at[k]=String(v);},getAttribute:function(k){return k in this.at?this.at[k]:null;},
  addEventListener:function(n,f){this.on[n]=f;},focus:function(){document.activeElement=this;},
  all:function(){return this.kids.reduce(function(a,k){return a.concat(k,k.all());},[]);},
  querySelector:function(s){return this.all().filter(function(e){return (' '+e.className+' ').indexOf(' '+s.slice(1)+' ')>=0;})[0]||null;}};
Object.defineProperty(E.prototype,'textContent',{get:function(){return this._t+this.kids.map(function(k){return k.textContent;}).join(' ');},set:function(v){this._t=v;}});
global.document={readyState:'complete',currentScript:{getAttribute:function(k){return k==='data-mode'?'none':null;}},head:new E('head'),body:new E('body'),
  documentElement:{getAttribute:function(){return 'th';}},createElement:function(t){return new E(t);},createElementNS:function(n,t){return new E(t);},addEventListener:function(){}};
global.location={pathname:PATH,search:'?lang='+LANG,origin:'x'};
global.window={location:global.location};window.self=window.top=window;
"""

_READ = r"""
window.KDNav.open(new E('button'));
var sheet=document.body.kids.filter(function(e){return e.id==='kdn-sheet';})[0];
function shown(e){for(;e;e=e.parent)if(e.hidden)return false;return true;}
function snap(){return {
  links:sheet.all().filter(function(e){return e.tag==='a';}).map(function(a){return {href:a.href,text:a.textContent.trim(),ink:a.kids.filter(function(k){return k.tag==='svg'&&k.at['aria-hidden']==='true';}).map(function(k){return k.kids.map(function(p){return p.at.d;}).join('');}),shown:shown(a),current:a.at['aria-current']||''};}),
  groups:sheet.all().filter(function(e){return e.className==='kdn-more';}).map(function(b){
    var ul=sheet.all().filter(function(e){return e.id&&e.id===b.at['aria-controls'];});
    return {name:b.textContent,ink:b.kids.filter(function(k){return k.tag==='svg'&&k.at['aria-hidden']==='true';}).map(function(k){return k.kids.map(function(p){return p.at.d;}).join('');}),open:b.at['aria-expanded'],lists:ul.length,visible:ul.length?!ul[0].hidden:null,heading:b.parent.tag};})};}
var out=[snap()];
sheet.all().filter(function(e){return e.className==='kdn-more';}).forEach(function(b){b.on.click();out.push(snap());});
console.log(JSON.stringify(out));
"""


def _menu(path="/", lang="th"):
    code = f"var PATH={json.dumps(path)},LANG={json.dumps(lang)};" + _DOM + NAV + _READ
    r = subprocess.run(["node", "-e", code], capture_output=True, text=True, timeout=20)
    assert r.returncode == 0, r.stderr[-800:]
    return json.loads(r.stdout.strip().splitlines()[-1])


def _first():
    return re.findall(r"'([^']+)'", re.search(r"var FIRST = \[([^\]]*)\]", NAV).group(1))


def _clean(href):
    return href.replace("?lang=en", "")


@needs_node
@pytest.mark.parametrize("lang", ["th", "en"])
def test_no_page_was_lost_and_none_is_listed_twice(lang):
    hrefs = [_clean(a["href"]) for a in _menu("/", lang)[0]["links"]]
    assert BEFORE <= set(hrefs), f"หน้าเหล่านี้หายจากเมนู: {sorted(BEFORE - set(hrefs))}"
    assert len(hrefs) == len(set(hrefs)), "มีหน้าขึ้นซ้ำในเมนู"
    assert all(a["text"].strip() for a in _menu("/", lang)[0]["links"])


@needs_node
def test_opening_view_is_short_and_starts_with_the_way_out():
    seen = [_clean(a["href"]) for a in _menu("/")[0]["links"] if a["shown"]]
    assert seen[0] == "/safe"                                   # ปุ่มฉุกเฉินมาก่อนทุกอย่าง
    assert seen[1:1 + len(_first())] == _first()
    assert len(_first()) <= 5, "หน้าที่ขึ้นมาก่อนเกิน 5 แล้วเมนูจะกลับไปรก"
    assert not any(g["visible"] for g in _menu("/")[0]["groups"])


@needs_node
def test_every_page_is_visible_after_one_more_tap():
    seen = set()
    for step in _menu("/"):
        seen |= {_clean(a["href"]) for a in step["links"] if a["shown"]}
    assert BEFORE <= seen


@needs_node
def test_only_one_group_is_open_at_a_time_and_screen_readers_are_told():
    steps = _menu("/")
    for n, step in enumerate(steps[1:]):
        for i, g in enumerate(step["groups"]):
            assert g["visible"] is (i == n) and g["open"] == ("true" if i == n else "false"), g
            assert g["lists"] == 1 and g["heading"] == "h2"


@needs_node
@pytest.mark.parametrize("path", ["/kidney", "/letter", "/static/sky.html"])
def test_group_of_the_current_page_is_already_open(path):
    now = [a for a in _menu(path)[0]["links"] if a["current"]]
    assert len(now) == 1 and now[0]["shown"]


@needs_node
@pytest.mark.parametrize("lang", ["th", "en"])
def test_each_group_says_what_is_inside(lang):
    for g in _menu("/", lang)[0]["groups"]:
        assert len(g["name"].split()) >= 3, g                   # ชื่อหมวด + บรรทัดบอกว่าข้างในมีอะไร


def test_first_pages_come_from_the_one_list():
    listed = re.findall(r"\['(/[^']*)',", NAV)
    assert all(h in listed for h in _first())


def test_closed_groups_stay_closed_whatever_the_page_css_says():
    # หน้าไหนตั้ง ul{display:...} ไว้ หมวดที่ปิดต้องไม่โผล่ (display ในเมนูชนะ hidden ของเบราว์เซอร์)
    assert ".kdn-sheet .kdn-g ul[hidden]{display:none}" in NAV
    assert re.search(r"\.kdn-sheet button\.kdn-more\{[^}]*min-height:60px", NAV)


def test_menu_text_sizes_are_written_so_browsers_accept_them():
    # font:500 16px/1.4 inherit ผิดไวยากรณ์ CSS เบราว์เซอร์ทิ้งทั้งบรรทัด ชื่อหมวดเลยเล็กเหลือ 13px บนเว็บจริง (22 ธ.ค.)
    css = NAV.split(".kdn-scrim{position:fixed", 1)[1]
    assert not re.search(r"font:[^;}'\"]+\sinherit", css)
    for rule, size in ((r"button\.kdn-more", "16px"), (r"button\.kdn-x", "24px")):
        body = re.search(r"\.kdn-sheet " + rule + r"\{([^}]*)\}", NAV).group(1)
        assert f"font-size:{size}" in body


def test_slash_sits_at_the_same_place_in_the_menu_and_its_header():
    # วัดจากขอบขวาไม่ได้: แถบเลื่อนบนคอมกินที่ด้านขวาของเมนู แต่ไม่กินในหัวเมนู เส้นจึงเหลื่อมกัน
    assert "right top/220px" not in NAV and "background-position:right" not in NAV
    assert NAV.count("SWEEP_BG + ',var(--kdn-bg)") == 2


@needs_node
def test_every_item_on_the_opening_view_has_its_own_symbol_and_still_a_name():
    """คนจำรูปทรงได้ก่อนอ่าน (22 ธ.ค. 2569) — แต่ละเรื่องมีสัญลักษณ์ของตัวเอง ไม่ซ้ำกัน
    ชื่อยังอยู่ข้างๆ เสมอ และโปรแกรมอ่านหน้าจอข้ามภาพไปอ่านชื่อ"""
    view = _menu("/")[0]
    top = {"/safe", *_first()}
    shapes = [a["ink"] for a in view["links"] if _clean(a["href"]) in top] + [g["ink"] for g in view["groups"]]
    assert len(shapes) == len(top) + 3 and all(len(s) == 1 and s[0] for s in shapes)
    assert len({s[0] for s in shapes}) == len(shapes)
    assert all(a["text"] for a in view["links"]) and all(g["name"].strip() for g in view["groups"])


def _light(hexa):
    c = [int(hexa[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    c = [v / 12.92 if v <= .03928 else ((v + .055) / 1.055) ** 2.4 for v in c]
    return .2126 * c[0] + .7152 * c[1] + .0722 * c[2]


def test_symbols_and_words_stand_out_from_the_menu_background():
    """ตัวหนังสือชัดอย่างน้อย 4.5:1 ทั้งบนพื้นและบนรอยดาบ · สัญลักษณ์อย่างน้อย 3:1 (WCAG)"""
    sheet = re.search(r"'\.kdn-sheet\{--kdn-bg:(#\w{6});--kdn-ink2:(#\w{6})", NAV)
    sweep = json.loads(re.search(r"var SWEEP = (.*);", NAV).group(1))[0][0]
    ink = json.loads(re.search(r"var INK = (\{\n.*?\n  \});", NAV, re.S).group(1))

    def ratio(a, b):
        hi, lo = sorted((_light(a), _light(b)), reverse=True)
        return (hi + .05) / (lo + .05)
    for back in (sheet.group(1), sweep):
        assert all(ratio(t, back) >= 4.5 for t in ("#f1ede4", "#e8cc7a", sheet.group(2)))
        assert all(ratio(v[0], back) >= 3 for v in ink.values())


def test_symbols_in_the_menu_match_the_drawing_script():
    # แก้รูปที่ scripts/build_menu_icons.py ที่เดียว แล้วรันไฟล์นั้น — กันแก้ตัวเลขในเมนูตรงๆ แล้วรูปหายตอนรันใหม่
    from scripts.build_menu_icons import block
    assert block() in NAV
