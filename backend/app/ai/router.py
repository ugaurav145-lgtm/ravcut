import time
from dataclasses import dataclass
from .providers import ProviderError
from .schema import parse


@dataclass
class Attempt:
    model: str
    input_tokens: int = 0
    output_tokens: int = 0
    cost_usd: float | None = None
    ok: bool = False


class AIUnavailable(Exception):
    def __init__(self, attempts):
        super().__init__("AI unavailable")
        self.attempts = attempts


def cost(p, reply):
    if p.price_in is None or p.price_out is None:
        return None
    return (reply.input_tokens * p.price_in + reply.output_tokens * p.price_out) / 1_000_000


def generate(system, messages, allowed, providers, sleep=time.sleep):
    attempts = []
    for index, p in enumerate(providers):
        tries = 2 if index == 0 else 1
        for number in range(tries):
            attempt = Attempt(p.model)
            attempts.append(attempt)
            try:
                reply = p.complete(system, messages)
            except ProviderError as e:
                if not e.fallback:
                    raise AIUnavailable(attempts)
                if e.retry and number + 1 < tries:
                    sleep(1)
                    continue
                break
            attempt.input_tokens = reply.input_tokens
            attempt.output_tokens = reply.output_tokens
            attempt.cost_usd = cost(p, reply)
            try:
                segments = parse(reply.text, allowed)
            except ValueError:
                break
            attempt.ok = True
            return segments, attempts
    raise AIUnavailable(attempts)
