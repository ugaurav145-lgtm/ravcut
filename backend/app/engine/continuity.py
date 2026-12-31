import re
from difflib import SequenceMatcher

USER_ACTION = r"\b(tum|aap)\b[^.!?]*\b(ho|hain)\b|\btu\b[^.!?]*\bhai\b"


def similar(a, b):
    return SequenceMatcher(None, a.lower(), b.lower()).ratio() > 0.85


def polish(segments, targets, previous):
    """Drop repeats, double turns and narration that acts for the user."""
    kept, spoke = [], set()
    for s in segments:
        if s.speaker is None:
            if re.search(USER_ACTION, s.text, re.I):
                continue
        elif s.speaker in spoke:
            continue
        repeated = any(similar(s.text, old) for old in previous[-20:])
        # A repeated line is kept only if it is a target's sole reply.
        if repeated and s.speaker not in targets:
            continue
        if s.speaker:
            spoke.add(s.speaker)
        kept.append(s)
    return kept
