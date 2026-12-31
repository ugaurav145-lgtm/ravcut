from collections import namedtuple
from app.engine.director import Scene, build_system, clean, resolve

ALL = ["Isha", "Meher", "Vivaan", "Kabir", "Miss Sharma"]
S = namedtuple("S", "speaker text")


def test_targets():
    assert resolve("To Meher: haan. To Isha: shak kyu? To Kabir: bhai", ALL) == ["Meher", "Isha", "Kabir"]
    assert resolve("Maine sawaal Meher se kiya tha, tumse nahi.", ALL) == ["Meher"]
    assert resolve("Vivaan, maine dekh liya", ALL) == ["Vivaan"]
    assert resolve("Sorry Isha, zyada ho gaya", ALL) == ["Isha"]
    assert resolve("Meher ko notes de diye", ALL) == []
    assert resolve("tum kya soch rahe ho?", ALL, "Kabir") == ["Kabir"]
    assert resolve("Isha, suno", ["Meher"]) == []


def test_clean():
    segments = [S("Isha", "a"), S("Meher", "b"), S("Kabir", "c")]
    kept, problems = clean(segments, ["Meher"], ["Isha", "Meher"])
    assert [s.speaker for s in kept] == ["Meher"]
    assert problems == []


def test_prompt_lists_only_present():
    text = build_system(Scene("canteen", "lunch", ["Meher"]), ["Meher"])
    assert "Meher speaks first" in text
    assert "Vivaan" not in text


def test_only_two_speakers_without_target():
    segments = [S(None, "n"), S("Kabir", "a"), S("Isha", "b"), S("Meher", "c")]
    kept, _ = clean(segments, [], ALL)
    assert [s.speaker for s in kept] == [None, "Kabir", "Isha"]
