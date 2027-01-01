import time
from app.ai.providers import ProviderError


class Resilient:
  """Retry the primary once, then use the backup."""

  def __init__(self, primary, backup=None, sleep=time.sleep):
    self.primary, self.backup, self.sleep = primary, backup, sleep
    self.used = []

  def complete(self, system, messages):
    last = None
    for name, provider, tries in (
        ("primary", self.primary, 2),
        ("backup", self.backup, 1),
    ):
      if provider is None:
        continue
      for attempt in range(tries):
        try:
          reply = provider.complete(system, messages)
          self.used.append(name)
          return reply
        except ProviderError as error:
          last = error
          if not error.retry:
            break
          if attempt + 1 < tries:
            self.sleep(2)
      if not last.fallback:
        break
    raise last
