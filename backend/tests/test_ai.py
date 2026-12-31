import uuid
import pytest
from app.ai.providers import ProviderError, Reply
from app.ai.router import AIUnavailable, generate
from app.ai.usage import record
from app.db import query

GOOD = '{"segments":[{"speaker":"Isha","text":"Haan?"}]}'


class Fake:
    price_in = price_out = 1.0

    def __init__(self, model, *results):
        self.model, self.results, self.calls = model, list(results), 0

    def complete(self, system, messages):
        self.calls += 1
        result = self.results.pop(0)
        if isinstance(result, Exception):
            raise result
        return Reply(result, 10, 5)


def run(*providers):
    return generate("s", [], {"Isha"}, providers, sleep=lambda s: None)


def test_primary_success_does_not_call_fallback():
    fallback = Fake("b")
    segments, _ = run(Fake("a", GOOD), fallback)
    assert segments[0].speaker == "Isha" and fallback.calls == 0


def test_retry_then_fallback():
    error = ProviderError("timeout", retry=True)
    primary = Fake("a", error, error)
    _, attempts = run(primary, Fake("b", GOOD))
    assert primary.calls == 2 and attempts[-1].model == "b"


def test_unknown_speaker_uses_fallback():
    bad = GOOD.replace("Isha", "User")
    _, attempts = run(Fake("a", bad), Fake("b", GOOD))
    assert [a.ok for a in attempts] == [False, True]


def test_blocked_reply_is_not_sent_to_fallback():
    fallback = Fake("b", GOOD)
    with pytest.raises(AIUnavailable):
        run(Fake("a", ProviderError("Blocked", fallback=False)), fallback)
    assert fallback.calls == 0


def test_both_fail():
    with pytest.raises(AIUnavailable):
        run(Fake("a", "junk"), Fake("b", "junk"))


def test_usage_saved():
    user = str(uuid.uuid4())
    query("INSERT INTO users (id) VALUES (:u)", u=user)
    _, attempts = run(Fake("a", GOOD))
    record(user, attempts)
    assert query("SELECT ok FROM usage_log WHERE user_id=:u", u=user) == [{"ok": True}]

def test_accepts_bare_array_in_code_fence():
    from app.ai.schema import parse
    raw = '```json\n[{"speaker":"Isha","text":"Haan?"}]\n```'
    assert parse(raw, {"Isha"})[0].speaker == "Isha"
