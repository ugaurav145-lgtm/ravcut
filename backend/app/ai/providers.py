import os
from dataclasses import dataclass
import requests

TIMEOUT = 20
MAX_TOKENS = 2000


class ProviderError(Exception):
    def __init__(self, message, retry=False, fallback=True):
        super().__init__(message)
        self.retry = retry
        self.fallback = fallback


@dataclass
class Reply:
    text: str
    input_tokens: int
    output_tokens: int


class Provider:
    default_url = ""

    def __init__(self, model, key, base_url="", price_in=None, price_out=None):
        self.model, self.key = model, key
        self.base_url = (base_url or self.default_url).rstrip("/")
        self.price_in, self.price_out = price_in, price_out

    def post(self, path, headers, body):
        try:
            r = requests.post(
                self.base_url + path, headers=headers, json=body, timeout=TIMEOUT
            )
        except requests.RequestException as e:
            raise ProviderError(type(e).__name__, retry=True)
        if r.status_code == 429 or r.status_code >= 500:
            raise ProviderError(f"HTTP {r.status_code}", retry=True)
        if r.status_code >= 400:
            raise ProviderError(f"HTTP {r.status_code}", fallback=r.status_code != 400)
        try:
            return r.json()
        except ValueError:
            raise ProviderError("Bad response")


class OpenAIProvider(Provider):
    default_url = "https://api.openai.com/v1"

    def complete(self, system, messages):
        data = self.post(
            "/chat/completions",
            {"Authorization": f"Bearer {self.key}"},
            {
                "model": self.model,
                "max_tokens": MAX_TOKENS,
                "messages": [{"role": "system", "content": system}, *messages],
            },
        )
        try:
            choice = data["choices"][0]
            if choice.get("finish_reason") == "content_filter":
                raise ProviderError("Blocked", fallback=False)
            usage = data.get("usage", {})
            return Reply(
                choice["message"]["content"] or "",
                usage.get("prompt_tokens", 0),
                usage.get("completion_tokens", 0),
            )
        except (KeyError, IndexError, TypeError):
            raise ProviderError("Bad response")


class AnthropicProvider(Provider):
    default_url = "https://api.anthropic.com/v1"

    def complete(self, system, messages):
        headers = {"x-api-key": self.key, "anthropic-version": "2023-06-01"}
        data = self.post(
            "/messages",
            headers,
            {
                "model": self.model,
                "max_tokens": MAX_TOKENS,
                "system": system,
                "messages": messages,
            },
        )
        if data.get("stop_reason") == "refusal":
            raise ProviderError("Blocked", fallback=False)
        try:
            text = "".join(b["text"] for b in data["content"] if b["type"] == "text")
            usage = data.get("usage", {})
            return Reply(
                text, usage.get("input_tokens", 0), usage.get("output_tokens", 0)
            )
        except (KeyError, TypeError):
            raise ProviderError("Bad response")


def from_env(prefix):
    def get(name):
        return os.getenv(f"{prefix}_{name}", "")

    if not get("MODEL") or not get("API_KEY"):
        return None
    cls = AnthropicProvider if get("KIND") == "anthropic" else OpenAIProvider
    price = lambda name: float(get(name)) if get(name) else None
    return cls(
        get("MODEL"),
        get("API_KEY"),
        get("BASE_URL"),
        price("PRICE_IN"),
        price("PRICE_OUT"),
    )
