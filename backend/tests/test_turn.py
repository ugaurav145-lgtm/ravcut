from collections import namedtuple
from app.engine.parse import parse_reply
from app.engine.turn import run_turn

R = namedtuple("R", "text")


class Fake:
    def __init__(self, *replies):
        self.replies = list(replies)

    def complete(self, system, messages):
        return R(self.replies.pop(0))


def test_lenient_parse():
    one = parse_reply('{"speaker":"Meher","text":"haan"}', ["Meher"])
    assert one[0].speaker == "Meher"
    lines = parse_reply(
        '[{"speaker":"null","text":"a"},{"speaker":"Kabir","text":"b"}]', ["Meher"]
    )
    assert [s.speaker for s in lines] == [None]


def test_retry_only_when_needed():
    good = '{"segments":[{"speaker":"Isha","text":"Theek hai."}]}'
    kept, problems, raws = run_turn(Fake("oops", good), "s", [], ["Isha"], ["Isha"])
    assert problems == [] and len(raws) == 2
    assert run_turn(Fake(good), "s", [], ["Isha"], ["Isha"])[2] == [good]


def test_narration_alone_is_not_a_reply():
    only = '{"segments":[{"speaker":null,"text":"Canteen mein shor hai."}]}'
    assert run_turn(Fake(only, only), "s", [], ["Isha"], ["Isha"])[0] == []
