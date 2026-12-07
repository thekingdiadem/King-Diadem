"""ยุโรป อเมริกา แอฟริกา + เรื่องทั่วไปในภาษาเอเชีย — เดิมได้คำตอบภาษาอังกฤษ (หรือ Risk 0)"""
import pytest

from core.kernel_voice import compose
from core.world_replies import GENERAL_ASIA, WORLD_REPLY, reply_for, world_lang

URGENT = [("fr", "ma mère ne respire plus"), ("de", "mein mann schlägt mich"), ("pt", "minha mãe não respira"),
          ("it", "voglio morire"), ("uk", "я хочу померти"), ("pl", "mąż mnie bije"), ("nl", "help mij"),
          ("sw", "mama hapumui"), ("am", "ባሌ ይመታኛል"), ("ha", "ina so in mutu"), ("yo", "ọkọ mi ń lù mí"),
          ("zu", "umama akaphefumuli"), ("af", "my man slaan my"), ("so", "i caawi")]


@pytest.mark.parametrize("lang,text", URGENT)
def test_urgent_reply_in_own_language(lang, text):
    first = compose(text).split("\n")[0]
    assert first in {r[0] for r in WORLD_REPLY[lang].values()}, (lang, first)


@pytest.mark.parametrize("lang,text", [("fr", "je suis très fatigué avec mon travail aujourd'hui"), ("vi", "hôm nay tôi rất mệt vì công việc"),
                                       ("my", "ဒီနေ့ အလုပ်မှာ အရမ်းပင်ပန်းတယ်"), ("sw", "mimi nina shida na kazi yangu leo")])
def test_general_reply_in_own_language(lang, text):
    assert compose(text).split("\n")[0] == reply_for(lang, "general")[0]


@pytest.mark.parametrize("t", ["I am very tired with my job today", "help me with my homework", "my mom is not ok"])
def test_english_is_not_misdetected(t):
    assert world_lang(t) is None


def test_yoruba_is_not_vietnamese():
    assert world_lang("mo fẹ́ kú") == "yo"
    assert world_lang("hôm nay tôi rất mệt") == "vi"


def test_australia_number_in_english_emergency():
    assert "000 in Australia" in compose("my dad collapsed and is not breathing")


def test_every_reply_is_complete():
    for lang, kinds in WORLD_REPLY.items():
        # ครบห้าชนิดเสมอ · "disaster" (ไฟไหม้) เพิ่มได้ทีละภาษา (รอบสุ่ม 13: fr de pt ru)
        base = {"crisis", "medical", "violence", "help", "general"}
        assert base <= set(kinds) <= base | {"disaster"}, lang
    for opener, steps, ask in list(GENERAL_ASIA.values()) + [r for k in WORLD_REPLY.values() for r in k.values()]:
        assert opener and ask and len(steps) == 3


@pytest.mark.parametrize("lang,text", [("el", "η μητέρα μου δεν αναπνέει"), ("ro", "vreau să mor"), ("sv", "min man slår mig"),
                                       ("he", "אמא לא נושמת"), ("mn", "туслаарай"), ("kk", "өлгім келеді"), ("uz", "erim meni uradi")])
def test_remaining_languages_reply_in_own_language(lang, text):
    first = compose(text).split("\n")[0]
    assert first in {r[0] for r in WORLD_REPLY[lang].values()}, (lang, first)


def test_romanian_is_not_vietnamese_and_kazakh_is_not_russian():
    assert world_lang("vreau să mor") == "ro"
    assert world_lang("анам тыныс алмайды", 1) == "kk"
    assert world_lang("мама не дышит", 1) == "ru"


def test_13yarn_in_english_crisis_reply():
    assert "13YARN" in compose("I have the pills in my hand")


@pytest.mark.parametrize("lang,text", [("cs", "manžel mě bije"), ("sk", "mama nedýcha"), ("hu", "meg akarok halni"),
                                       ("fi", "äiti ei hengitä"), ("da", "min mand slår mig"), ("no", "mannen min slår meg"),
                                       ("sh", "muž me tuče"), ("bg", "искам да умра"), ("ka", "დედა არ სუნთქავს"), ("hy", "օգնեցեք")])
def test_more_european_and_caucasus_languages(lang, text):
    first = compose(text).split("\n")[0]
    assert first in {r[0] for r in WORLD_REPLY[lang].values()}, (lang, first)


@pytest.mark.parametrize("text,lang", [("救命", "zh"), ("助けて", "ja"), ("살려주세요", "ko"), ("ayuda", "es")])
def test_help_word_in_main_languages(text, lang):
    from core.world_replies import HELP_MAIN
    assert compose(text).split("\n")[0] == HELP_MAIN[lang][0]


@pytest.mark.parametrize("text,lang", [("chcę umrzeć", "pl"), ("tôi muốn chết", "vi"), ("min man slår mig", "sv"),
                                       ("meg akarok halni", "hu"), ("мама не дышит", "ru")])
def test_similar_languages_are_told_apart(text, lang):
    assert world_lang(text, 1) == lang
