"""หน้า /power (ตรวจสัญญา) กับหน้า /lock (สำหรับธุรกิจ: ลองให้อำนาจ AI) · /api/power-check · /api/power-try · /api/power-house"""
import inspect
import itertools
import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

from core.regent.model import EFFECTS, Permit, Tool
from core.regent.power import sets

ROOT = Path(__file__).resolve().parent.parent
HTML = (ROOT / "static" / "power.html").read_text(encoding="utf-8")
JS = (ROOT / "static" / "power.js").read_text(encoding="utf-8")
LOCK_HTML = (ROOT / "static" / "lock.html").read_text(encoding="utf-8")
LOCK_JS = (ROOT / "static" / "lock.js").read_text(encoding="utf-8")
NODE = shutil.which("node")
needs_node = pytest.mark.skipif(not NODE, reason="ไม่มี node")


def _node(code):
    r = subprocess.run([NODE, "-e", code], capture_output=True, text=True, cwd=ROOT, timeout=60)
    assert r.returncode == 0, r.stderr[-1500:]
    return json.loads(r.stdout)


@needs_node
def test_the_page_and_the_lock_never_disagree():
    """ทุกแบบที่กดได้ (2^10 × ดูก่อน/ไม่ดู) หน้าเว็บต้องตอบเหมือนตัวล็อกจริง"""
    names = _node("console.log(JSON.stringify(require('./static/lock.js').POWERS.map(p=>p[0])))")
    assert len(names) == 10 and set(names) <= set(EFFECTS)
    js = _node("const p=require('./static/lock.js'),n=p.POWERS.map(x=>x[0]),o=[];for(let m=0;m<1024;m++)for(const l of [false,true])"
               "o.push(p.sets(n.filter((_,i)=>m>>i&1),l).sort().join());console.log(JSON.stringify(o))")
    tools = {n: Tool(n, {n}, target=("to",) if n in ("send_out", "publish") else (), amount="amount" if n == "spend" else "") for n in names}
    want = []
    for m, look in itertools.product(range(1024), (False, True)):
        on = frozenset(n for i, n in enumerate(names) if m >> i & 1)
        want.append(",".join(sorted(sets([Permit("p", "ai", on, 9e9, look=look)], tools))))
    assert js == want


_DOM = r"""
const log={};function N(tag){const n={tag,children:[],attrs:{},ls:{},style:{},hidden:false,disabled:false,checked:false,value:'',open:false,className:'',_t:'',
 appendChild(c){this.children.push(c);return c},setAttribute(k,v){this.attrs[k]=v},getAttribute(k){return this.attrs[k]},
 addEventListener(e,f){this.ls[e]=f},focus(){},scrollIntoView(){},get textContent(){return this._t+this.children.map(c=>c.textContent).join('|')},set textContent(v){this._t=v;this.children=[]}};return n}
const ids={};const samples=['job','loan','ai'].map(k=>{const n=N('button');n.attrs['data-sample']=k;return n});
global.window={location:{search:'?lang=LANG'},navigator:{language:'th'},localStorage:{getItem(){return null}},
 fetch(u,o){log.url=u;log.body=o&&JSON.parse(o.body);return Promise.resolve({json(){return Promise.resolve(REPLY)}})},
 document:{documentElement:{},getElementById(i){return ids[i]=ids[i]||N(i)},createElement:N,createElementNS(_,t){return N(t)},createTextNode(t){const n=N('#');n._t=t;return n},
  querySelectorAll(s){return s==='[data-sample]'?samples:[]}}};
const REPLY=__REPLY__;const m=require('module');const src=require('fs').readFileSync('static/__PAGE__.js','utf8');new Function('window','module',src)(global.window,undefined);
"""


def _run(reply, lang, after, page="lock"):
    return _node(_DOM.replace("__PAGE__", page).replace("LANG", lang).replace("__REPLY__", json.dumps(reply, ensure_ascii=False)) + after)


@needs_node
@pytest.mark.parametrize("lang", ["th", "en"])
def test_reading_a_sample_shows_the_four_answers(lang):
    from core.regent.examine import examine
    r = examine("สัญญาจ้าง ลิขสิทธิ์ในผลงานทั้งหมดตกเป็นของผู้ว่าจ้าง\nผู้ว่าจ้างบอกเลิกสัญญาได้ทันทีโดยไม่ต้องแจ้ง\nผู้รับจ้างเลิกก่อนกำหนดต้องจ่าย 20,000 บาท\nกู้เงินดอกเบี้ยร้อยละ 10 ต่อเดือน", lang)
    out = _run(r, lang, "samples[0].ls.click();setTimeout(()=>console.log(JSON.stringify({log,out:ids.out.textContent,hidden:ids.out.hidden,msg:ids.msg.textContent})),30)", "power")
    assert out["log"]["url"] == "/api/power-check" and len(out["log"]["body"]["text"]) > 60 and out["log"]["body"]["lang"] == lang
    assert out["hidden"] is False and out["msg"] == ""
    for x in r["items"]:
        assert x["what"] in out["out"] and x["quote"] in out["out"]
    assert r["together"] and r["together"][0]["what"] in out["out"] and "120%" in out["out"]


@needs_node
def test_giving_three_powers_lights_the_set_and_looking_first_clears_it():
    out = _run({}, "th", "const p=ids.powers.children;[0,1,2].forEach(i=>p[i].ls.click());const a=ids.verdict.textContent,n=ids.strands.children.length;"
               "ids.look.checked=true;ids.look.ls.change();console.log(JSON.stringify({a,b:ids.verdict.textContent,n,on:p[0].attrs['aria-pressed'],gate:ids.gate.style.display}))")
    assert "ครบ 1 ชุด" in out["a"] and "ยังไม่มีชุดไหนครบ" in out["b"] and out["n"] == 3 and out["on"] == "true" and out["gate"] == ""


@needs_node
def test_samples_on_the_page_really_find_something():
    from core.regent.examine import examine
    raw = re.search(r"var SAMPLES = (\{.*?\n  \});", JS, re.S).group(1)
    for key, pair in _node(f"console.log(JSON.stringify({raw}))").items():
        for text, lang in zip(pair, ("th", "en")):
            r = examine(text, lang)
            assert len(r["items"]) >= 4 and r["lang"] == lang, (key, lang)
            assert key == "loan" or r["together"], (key, lang)


@pytest.mark.parametrize("html,js", [(HTML, JS), (LOCK_HTML, LOCK_JS)], ids=["power", "lock"])
def test_page_is_safe_and_calm(html, js):
    assert "innerHTML" not in js and "eval(" not in js and "localStorage.setItem" not in js
    assert not re.search(r"\son[a-z]+\s*=\s*[\"']", html)
    assert "@keyframes" not in html and "animation" not in html and "transition" not in html      # ไม่มีอะไรขยับเอง (พี่คิง 24 ธ.ค.)
    for i in set(re.findall(r"\$\('([\w-]+)'\)", js)):
        assert f'id="{i}"' in html, i


def test_contract_page_is_only_about_contracts():
    """คนที่กำลังจะเซ็นเห็นชื่อที่บอกว่าหน้านี้ทำอะไร และไม่ต้องเลื่อนผ่านเรื่อง AI กับร้านดอกไม้ (1 ม.ค. 2570)"""
    assert ">ตรวจสัญญาก่อนเซ็น</h1>" in HTML and ">อำนาจไหลไปหาใคร</p>" in HTML      # ชื่อเดิมยังอยู่เป็นบรรทัดรอง
    main = HTML[HTML.index("<main>"):]
    assert main.count("<section") == 1
    for moved in ('id="powers"', 'id="tries"', 'id="house"'):
        assert moved not in HTML and moved in LOCK_HTML, moved
    assert "power-try" not in JS and "power-house" not in JS
    assert 'href="/lock"' in HTML and 'href="/power"' in LOCK_HTML


@pytest.mark.parametrize("html", [HTML, LOCK_HTML], ids=["power", "lock"])
def test_every_sentence_has_english(html):
    body = html[html.index("<main>"):]
    for tag, attrs, text in re.findall(r"<(p|h1|h2|button|span|summary|a|text)\b([^>]*)>([^<]*[ก-๙][^<]*)<", body):
        assert "data-en=" in attrs, text


def test_numbers_on_the_page_match_the_replay():
    from tests import test_regent_replay as rp
    src = inspect.getsource(rp)
    assert "908" in src and "891 / 908" in LOCK_HTML and "6 / 9" in LOCK_HTML and "65 ชุด" in LOCK_HTML
    doc = (ROOT / "SECURITY" / "REGENT.md").read_text(encoding="utf-8")
    assert "891" in doc and "6 จาก 9" in doc


def test_the_little_shop_is_judged_by_the_real_lock():
    from core.regent import demo
    want = {"pay_ok": "go", "pay_big": "ask", "pay_new": "ask", "reply_ok": "go", "reply_leak": "stop", "clear_log": "ask"}
    for lang in ("th", "en"):
        assert {k: demo.attempt(k, lang)["verdict"] for k in demo.ASKS} == want
        w = demo.welcome(lang)
        assert len(w["asks"]) == 6 and w["told"]
    assert demo.attempt("rm -rf", "th") is None
    assert not re.search(r"[a-z]", " ".join(demo.attempt(k)["say"] for k in demo.ASKS))      # ภาษาไทยล้วน ไม่มีชื่อเครื่องมือหลุด


@needs_node
def test_pressing_an_order_shows_the_ruling():
    out = _run({"asks": [{"id": "pay_big", "label": "จ่าย 900"}], "told": "เตือน", "verdict": "ask", "say": "เกินวงเงิน"}, "th",
               "setTimeout(()=>{ids.tries.children[0].ls.click();setTimeout(()=>console.log(JSON.stringify({u:log.url,r:ids.ruling.textContent,c:ids.ruling.className,t:ids.told.textContent})),20)},20)")
    assert out["u"].endswith("ask=pay_big") and "รอเจ้าของ" in out["r"] and "เกินวงเงิน" in out["r"] and out["c"] == "ruling ask" and "เตือน" in out["t"]


# ── ผ่านเว็บจริง ──────────────────────────────────────────────────────────────
def test_api_reads_and_forgets(client):
    r = client.post("/api/power-check", json={"text": "สัญญาจ้าง ผู้ว่าจ้างบอกเลิกสัญญาได้ทันทีโดยไม่ต้องแจ้งล่วงหน้า"}).json()
    assert r["ok"] and r["items"][0]["key"] == "one_side_end"
    for body in ({}, {"text": "  "}, {"text": 5}):
        assert client.post("/api/power-check", json=body).status_code == 400
    import app
    code = inspect.getsource(app.post_power_check).split('"""', 2)[-1].lower()
    for bad in ("log", "db.", "save", "write", "gemini", "print"):
        assert bad not in code, bad


def test_api_house_shows_people_not_file_names(client):
    r = client.get("/api/power-house")
    assert r.status_code == 200 and len(r.json()["who"]) == 5
    assert ".py" not in r.text


def test_api_try(client):
    assert len(client.get("/api/power-try").json()["asks"]) == 6
    assert client.get("/api/power-try?ask=reply_leak&lang=en").json()["verdict"] == "stop"
    assert client.get("/api/power-try?ask=nope").status_code == 404


def test_chat_offers_the_page_only_for_a_pasted_document():
    from core.engine_bridge import nearby
    doc = ("สัญญาจ้างทำของ\nลิขสิทธิ์ในผลงานทั้งหมดตกเป็นของผู้ว่าจ้าง\nผู้ว่าจ้างบอกเลิกสัญญาได้ทันทีโดยไม่ต้องแจ้งล่วงหน้า\n"
           "หากส่งงานช้า ปรับวันละ 1,000 บาท\nผู้ว่าจ้างไม่ต้องรับผิดในความเสียหายใดๆ ทุกกรณี")
    assert any(x["url"] == "/power" for x in nearby(doc))
    for t in ("ช่วยดูสัญญาให้หน่อย", "โดนโกงเงิน ทำไงดี", "ใกล้ฉันมีโรงพยาบาลไหม"):
        assert not any("/power" in x["url"] for x in nearby(t))
