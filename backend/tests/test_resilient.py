import pytest
from app.ai.providers import ProviderError
from app.engine.resilient import Resilient


def failure(retry, fallback):
  error = ProviderError.__new__(ProviderError)
  error.retry, error.fallback = retry, fallback
  return error


class Fake:

  def __init__(self, *results):
    self.results = list(results)

  def complete(self, system, messages):
    result = self.results.pop(0)
    if isinstance(result, Exception):
      raise result
    return result


def test_retry_then_backup():
  model = Resilient(
      Fake(failure(True, True), failure(True, True)),
      Fake("ok"),
      sleep=lambda s: None,
  )
  assert model.complete("s", []) == "ok"
  assert model.used == ["backup"]


def test_retry_succeeds():
  model = Resilient(
      Fake(failure(True, True), "ok"), Fake(), sleep=lambda s: None
  )
  assert model.complete("s", []) == "ok"
  assert model.used == ["primary"]


def test_blocked_is_not_sent_to_backup():
  model = Resilient(Fake(failure(False, False)), Fake("ok"))
  with pytest.raises(ProviderError):
    model.complete("s", [])
