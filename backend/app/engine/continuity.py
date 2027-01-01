import re
from difflib import SequenceMatcher

USER_ACTION = r"^\s*(tum|tu|aap)\b"
ARRIVAL = r"darwaz|\bandar\s+aa|\b(aayi|aayin|enters?)\b|dikhayi\s+d"


def similar(a, b):
    return SequenceMatcher(None, a.lower(), b.lower()).ratio() > 0.85


def polish(segments, targets, previous, settled=(), muted=()):
    """Drop repeats, double turns, re-entries and stale topics."""
    def stale(text):
        return any(re.search(p, text, re.I) for p in muted)

    fresh = any(s.speaker and not stale(s.text) for s in segments)
    kept, spoke = [], set()
    for s in segments:
        if s.speaker is None:
            if re.search(USER_ACTION, s.text, re.I):
                continue
            if re.search(ARRIVAL, s.text, re.I) and any(n in s.text for n in settled):
                continue
        elif s.speaker in spoke:
            continue
        elif s.speaker not in targets and fresh and stale(s.text):
            continue
        repeated = any(similar(s.text, old) for old in previous[-20:])
        if repeated and s.speaker not in targets:
            continue
        if s.speaker:
            spoke.add(s.speaker)
        kept.append(s)
    return kept
