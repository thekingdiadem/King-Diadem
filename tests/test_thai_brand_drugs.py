"""ชื่อการค้ายาไทย/GPO และยาเม็ดรวม ต้องแตกเป็นสารจริงก่อนเช็กยาตีกัน (สเปก Medical 14)"""
import pytest

from core.drug_pairs import check, substances


@pytest.mark.parametrize("text,subs", [
    ("กิน Janumet อยู่", {"metformin"}),
    ("Galvus Met วันละ 2 เม็ด", {"metformin"}),
    ("ยา Exforge", {"amlodipine", "arb"}),
    ("Hyzaar", {"arb", "diuretic"}),
    ("Minidiab ก่อนอาหาร", {"sulfonylurea"}),
    ("Maforan 3 mg", {"warfarin"}),
    ("Hidil 600", {"fibrate_gem"}),
])
def test_brands_unpack_to_generics(text, subs):
    assert subs <= set(substances(text))


@pytest.mark.parametrize("text,lvl", [
    ("กิน Renitec กับ Cozaar ด้วยกันได้ไหม", "danger"),          # ACEI + ARB ซ้ำซ้อน
    ("หมอให้ Hidil กับ simvastatin", "danger"),                   # gemfibrozil + statin
    ("Lipanthyl กับ atorvastatin กินคู่กันได้ไหม", "caution"),
    ("Exforge กับ Zocor 40", "caution"),                          # amlodipine + simvastatin
    ("Maforan กับ Difelene", "danger"),                           # warfarin + NSAID
])
def test_brand_pairs_flagged(text, lvl):
    _, found = check(text)
    assert found and found[0][2] == lvl, found


def test_simvastatin_with_macrolide_still_danger():
    _, found = check("ซิมวาสแตตินกับคลาริโทรมัยซิน")
    assert found[0][2] == "danger"
