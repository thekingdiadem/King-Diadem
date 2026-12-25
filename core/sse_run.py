"""/run แบบสตรีม (Server-Sent Events) — ให้คนเห็นว่ามีคนฟังอยู่ตั้งแต่วินาทีแรก

ขั้นที่ 1 (ปลอดภัยไว้ก่อน): คำตอบทั้งก้อนผ่านด่านความปลอดภัยครบก่อนส่ง (เติมประตู "คุยกับคนจริง" · เบอร์ระดับ 2 ·
ตัวกรอง) เหมือน JSON ทุกอย่าง แล้วค่อยทยอยส่งเป็นชิ้น — ไม่มีข้อความที่ยังไม่ผ่านการตรวจหลุดถึงผู้ใช้
ระหว่างรอ ส่งชื่อขั้นที่ระบบทำอยู่ (core/progress) และ keepalive ทุก 15 วิ กัน proxy ตัดสาย

ขั้นที่ 2: ระหว่างรอ AI ส่งคำตอบจากสมการของระบบ (ผ่านด่านเดียวกับตอน AI ล่ม) เป็นเฟรม draft ให้อ่านไปก่อน
  แล้วคำตอบสุดท้ายที่ตรวจครบ (token) มาแทนที่ — ข้อความดิบของ AI ที่ยังไม่ตรวจ ไม่ถูกส่งออกไป
  กฎอ่านข้อความไม่ออก → ไม่มีเฟรม draft (core/not_read.show_while_waiting) เหลือแค่ชื่อขั้นที่ทำอยู่

ลำดับเฟรม: start → progress* → draft? → progress* → token+ → metadata → done   (ล้ม: start → error → done)
- ทุกเฟรม data: เป็น JSON บรรทัดเดียว · คั่นด้วย \\n\\n · เฟรม done ปิดท้ายเสมอ
"""
import json
import queue
import threading
import time

from fastapi.responses import JSONResponse, StreamingResponse

from core.second_eye import scrub

HEADERS = {"Cache-Control": "no-cache, no-transform", "Connection": "keep-alive", "X-Accel-Buffering": "no"}
KEEPALIVE_S = 15.0
CHUNK = 24          # ตัวอักษรต่อชิ้น — เล็กพอให้ดูเหมือนกำลังพิมพ์ ใหญ่พอไม่ให้เฟรมเยอะเกิน


def frame(event: str, data: dict) -> str:
    return f"event: {event}\ndata: {json.dumps(data, ensure_ascii=False, separators=(',', ':'))}\n\n"


def chunks(text: str, n: int = CHUNK):
    """ตัดเป็นชิ้น โดยพยายามตัดที่ช่องว่าง/ขึ้นบรรทัด ไม่ตัดกลางคำ"""
    i = 0
    while i < len(text):
        j = min(len(text), i + n)
        if j < len(text):
            k = max(text.rfind(" ", i, j + 8), text.rfind("\n", i, j + 8))
            if k > i:
                j = k + 1
        yield text[i:j]
        i = j


def _events(work, rid):
    from core import progress as _progress
    yield frame("start", {"t": int(time.time() * 1000)})
    box: queue.Queue = queue.Queue(maxsize=1)

    def run():
        try:
            box.put(("ok", work()))
        except Exception as e:                     # work() มีชั้นสุดท้ายของมันเองแล้ว ตรงนี้กันไว้อีกชั้น
            box.put(("err", type(e).__name__))

    threading.Thread(target=run, daemon=True).start()
    seen, last = 0, time.monotonic()
    while True:
        try:
            kind, res = box.get(timeout=0.5)
            break
        except queue.Empty:
            pass
        stages = (_progress.read(rid) or {}).get("stages") or [] if rid else []
        for st in stages[seen:]:
            yield frame("progress", {"stage": st.get("stage"), "note": st.get("note") or ""})
            last = time.monotonic()
        seen = max(seen, len(stages))
        d = _progress.take_draft(rid) if rid else None
        if d:                                       # ขั้น 2: คำตอบจากสมการ (ตรวจแล้ว) ขึ้นก่อน AI ตอบเสร็จ
            yield frame("draft", {"t": scrub(d)})
            last = time.monotonic()
        if time.monotonic() - last >= KEEPALIVE_S:     # เงียบนาน proxy อาจตัดสาย — ส่งบรรทัดว่างแบบคอมเมนต์
            yield ": keepalive\n\n"
            last = time.monotonic()
    if kind == "err" or isinstance(res, JSONResponse) or not isinstance(res, dict):
        body, status = {"error": "ระบบขัดข้องชั่วคราว ลองส่งใหม่อีกครั้งนะคะ"}, 500
        if isinstance(res, JSONResponse):
            try:
                body, status = json.loads(bytes(res.body).decode("utf-8")), res.status_code
            except Exception:
                pass
        yield frame("error", {**body, "status": status})
        yield frame("done", {"ok": False})
        return
    text = scrub(str(res.get("ai_response") or ""))      # ตัดป้ายภายในก่อนหั่นเป็นชิ้น — หั่นแล้วป้ายจะขาดครึ่งและจับไม่ได้
    for part in chunks(text):
        yield frame("token", {"t": part})
    meta = {k: v for k, v in res.items() if k != "ai_response"}
    yield frame("metadata", meta)
    yield frame("done", {"ok": True})


def stream(work, rid=None) -> StreamingResponse:
    return StreamingResponse(_events(work, rid), media_type="text/event-stream; charset=utf-8", headers=HEADERS)
