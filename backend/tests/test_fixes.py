from collections import namedtuple
from app.engine.continuity import polish
from app.engine.parse import parse_reply
from app.engine.state import Memory, relevant

S = namedtuple("S", "speaker text")


def test_broken_json_keeps_all_lines():
    raw = '{"speaker":"Meher","text":"a"}, {"speaker":"Isha","text":"b"}]}'
    assert [s.speaker for s in parse_reply(raw, ["Meher", "Isha"])] == ["Meher", "Isha"]


def test_narration_field():
    raw = '{"narration":"Shor hai.","segments":[{"speaker":"Isha","text":"b"}]}'
    assert [s.speaker for s in parse_reply(raw, ["Isha"])] == [None, "Isha"]


def test_no_second_entry_or_stale_topic():
    entry = S(None, "Miss Sharma darwaze par aayin.")
    old = S("Miss Sharma", "Project list kahan hai?")
    new = S("Isha", "Theek hai.")
    assert polish([entry, old, new], ["Isha"], [], ["Miss Sharma"], ["list"]) == [new]


def test_fact_only_when_mentioned():
    memories = [Memory("notes returned", ["Meher"], r"\bnotes?\b")]
    assert relevant(memories, "canteen me kya hai?") == []
    assert relevant(memories, "notes ka kya hua?") == memories
