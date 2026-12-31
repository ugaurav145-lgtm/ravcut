import re
from app.engine.state import change

# kind: (pattern, love change, hate change). Insults are checked first.
RULES = {
    "insult": (r"\b(chup|bakwas|pagal|stupid|idiot|nafrat|hate you)\b", -3, 3),
    "apology": (r"\b(sorry|maaf)\b", 1, -3),
    "kind": (r"\b(thanks|thank you|shukriya|accha laga|achha laga)\b", 2, -2),
}
REFUSAL = r"\b(sorry|thanks)\s+(nahi|nahin)\b|\b(nahi|nahin)\s+(bolunga|maangunga)\b"


def part_for(text, name):
    """In 'To Meher: ... To Isha: ...' each character gets only their part."""
    m = re.search(rf"\bto\s+{name}\s*:(.*?)(?=\bto\s+[\w ]+?:|$)", text, re.I | re.S)
    return m.group(1) if m else text


def react(text, targets, relations, seen):
    """Update relations in place. seen holds recent (name, kind) pairs."""
    for name in targets:
        if name not in relations:
            continue
        part = part_for(text, name)
        for kind, (pattern, love_delta, hate_delta) in RULES.items():
            if not re.search(pattern, part, re.I):
                continue
            refused = kind != "insult" and re.search(REFUSAL, part, re.I)
            if not refused and (name, kind) not in seen[-5:]:
                love, hate = relations[name]
                relations[name] = (change(love, love_delta), change(hate, hate_delta))
                seen.append((name, kind))
            break
    return relations
