"""ยาชื่อคล้ายกัน (LASA) — สเปก Medical 13"""
import pytest

from core.kernel_voice import compose
from core.lasa import check


@pytest.mark.parametrize("text,needle", [
    ("หมอให้ Losartan 1 mg ก่อนนอน", "Lorazepam"),
    ("Amlodipine 25 mg ก่อนนอน", "Amitriptyline"),
    ("Gliclazide 5 mg", "Glipizide"),
    ("Glipizide 60 mg", "Gliclazide"),
    ("Glip... 5 mg 1x2 ac", "เขียนไม่ครบ"),
    ("Losa~~ 50 mg 1x1 pc", "เขียนไม่ครบ"),
    ("Warfarin .5 mg 1x1 hs", "0.5"),
    ("Glipizide 5 mg 1x1 hs", "ก่อนอาหาร"),
])
def test_lasa_flags(text, needle):
    assert any(needle in th for th, _ in check(text)), check(text)


@pytest.mark.parametrize("text", ["Losartan 50 mg", "Metformin 500 mg 1x2 pc", "Amlodipine 5 mg เช้า",
                                  "Glipizide 5 mg ก่อนอาหารเช้า", "Enalapril 5 mg 1x1 pc", "กินพารา 500 mg"])
def test_usual_doses_are_quiet(text):
    assert check(text) == []


def test_chat_says_ask_pharmacist():
    r = compose("หมอให้ Losartan 1 mg ก่อนนอน")
    assert "เภสัชกร" in r and "Lorazepam" in r
