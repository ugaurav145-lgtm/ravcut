from collections import namedtuple
from app.engine.continuity import polish

S = namedtuple("S", "speaker text")


def test_repeats():
    old = ["Shak nahi hai, reality check hai."]
    line = S("Isha", "Shak nahi hai, reality check hai!")
    assert polish([line], [], old) == []
    assert polish([line], ["Isha"], old) == [line]


def test_one_turn_per_speaker():
    lines = [S("Isha", "Pehli baat."), S("Isha", "Doosri alag baat.")]
    assert polish(lines, ["Isha"], []) == lines[:1]


def test_no_user_actions():
    bad = S(None, "Tum muskurate ho.")
    good = S(None, "Kabir tumhari taraf dekhta hai.")
    assert polish([bad, good], [], []) == [good]
