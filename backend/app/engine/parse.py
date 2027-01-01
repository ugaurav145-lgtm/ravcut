import json
import re
from app.ai.schema import Segment

NARRATOR = {"", "null", "none", "narration", "narrator"}


def parse_reply(raw, allowed):
    """Collect every usable line, even when the outer JSON is broken."""
    items = []
    top = re.search(r'"narration"\s*:\s*("(?:[^"\\]|\\.)*")', raw)
    if top:
        try:
            items.append({"speaker": None, "text": json.loads(top.group(1))})
        except ValueError:
            pass
    for block in re.findall(r"\{[^{}]*\}", raw):
        try:
            items.append(json.loads(block))
        except ValueError:
            continue
    kept = []
    for item in items:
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
