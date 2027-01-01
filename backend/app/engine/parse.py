import json
import re
from app.ai.schema import Segment

NARRATOR = {"", "null", "none", "narration", "narrator"}


def parse_reply(raw, allowed):
    """Lenient parsing: drop a bad line instead of losing the whole reply."""
    start = re.search(r"[\[{]", raw)
    if not start:
        raise ValueError("no JSON")
    data, _ = json.JSONDecoder().raw_decode(raw[start.start():])
    items = data.get("segments", [data]) if isinstance(data, dict) else data
    kept = []
    for item in items if isinstance(items, list) else []:
        if not isinstance(item, dict):
            continue
        speaker = item.get("speaker")
        if isinstance(speaker, str) and speaker.strip().lower() in NARRATOR:
            speaker = None
        text = str(item.get("text") or "").strip()
        if not text or (speaker is not None and speaker not in allowed):
            continue
        kept.append(Segment(speaker=speaker, text=text[:1500]))
    if not kept:
        raise ValueError("no usable lines")
    return kept[:12]
