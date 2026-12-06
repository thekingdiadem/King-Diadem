"""ซีดในคนท้องตามไตรมาส: ต่ำกว่า 11 (ไตรมาส 1, 3) · ต่ำกว่า 10.5 (ไตรมาส 2) — CDC 1998 / กรมอนามัย"""
import pytest

from core.lab_values import read


def _hb(t):
    return next(x for x in read(t) if x[0] == "hb")


@pytest.mark.parametrize("t,grade", [
    ("ตั้งครรภ์ 5 เดือน ผลเลือด Hb 10.6", "watch"),          # ไตรมาส 2 ผ่อนถึง 10.5
    ("ท้องได้ 20 สัปดาห์ ผลเลือด Hb 10.4", "high"),
    ("ท้อง 8 เดือน ผลเลือด Hb 10.8", "high"),             # ไตรมาส 3 ใช้ 11
    ("ตั้งครรภ์ 10 สัปดาห์ ผลเลือด Hb 11.4", "watch"),
    ("คนท้องฝากครรภ์เจาะเลือดได้ Hb 10.8 g/dL", "high"),  # ไม่รู้ไตรมาส ใช้ 11 (ปลอดภัยไว้ก่อน)
])
def test_trimester_cutoffs(t, grade):
    assert _hb(t)[2] == grade


def test_anemia_advice_mentions_iron_and_thal_screen():
    th = _hb("ท้อง 8 เดือน ผลเลือด Hb 10.8")[3]
    assert "ธาตุเหล็ก" in th and "ธาลัสซีเมีย" in th


def test_belly_pain_is_not_pregnancy():
    assert "คนท้อง" not in _hb("ปวดท้อง ผลเลือด Hb 11.5")[3]


def test_severe_anemia_still_urgent_in_pregnancy():
    assert _hb("ตั้งครรภ์ 5 เดือน ผลเลือด Hb 6.4")[2] == "urgent"


def test_not_pregnant_uses_adult_female_cutoff():
    assert "คนท้อง" not in _hb("ผู้หญิงไม่ตั้งครรภ์ ตรวจสุขภาพประจำปีได้ Hb 11.8 g/dL")[3]
