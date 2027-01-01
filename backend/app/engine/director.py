import re
from dataclasses import dataclass

# Draft profiles. All characters are adults.
PROFILES = {
    "Isha": "sharp, proud, sarcastic rival; guarded; warms up very slowly",
    "Meher": "calm, observant, logical; speaks briefly and honestly",
    "Vivaan": "mischievous prankster; playful, deflects with jokes",
    "Kabir": "loyal, easygoing, funny; calls the user bhai",
    "Miss Sharma": "strict but fair teacher; formal, short sentences",
}
NAMES = "|".join(PROFILES)


@dataclass
class Scene:
    location: str
    time: str
    present: list


def _proper(name):
    return next(n for n in PROFILES if n.lower() == name.lower())


def resolve(text, present, last_target=None):
    """Return the characters the user is talking to, in order."""
    found = [_proper(m.group(1)) for m in re.finditer(rf"\bto\s+({NAMES})\s*:", text, re.I)]
    if not found:
        hits = []
        asked = re.search(r"\b(sawaal|pucha|poocha)\b", text, re.I)
        for name in PROFILES:
            patterns = [
                rf"^\s*{name}\s*([,:!?]|$)",
                rf"\b(sorry|hey|arre|thanks|oye)\s+{name}\b(?!\s+(ko|ka|ki|ke|ne)\b)",
            ]
            if asked:
                patterns.append(rf"\b{name}\s+se\b")
            for p in patterns:
                m = re.search(p, text, re.I)
                if m:
                    hits.append((m.start(), name))
                    break
        found = [name for _, name in sorted(hits)]
    if not found and last_target and re.search(r"\b(tu|tum|tumne|tumhe|tumse|tera|tumhara)\b", text, re.I):
        found = [last_target]
    return [n for n in dict.fromkeys(found) if n in present]


def build_system(scene, targets):
    cast = "\n".join(f"- {n}: {PROFILES[n]}" for n in scene.present)
    who = (
        f"The user is speaking to: {', '.join(targets)}. {targets[0]} speaks first. "
        "Each of them answers what was asked of them, directly. Others stay quiet "
        "unless they have a strong reason."
        if targets
        else "Choose only the 1 or 2 characters who would naturally reply."
    )
    check = (
        f"\nBefore answering, check that segments include: {', '.join(targets)}."
        if targets
        else ""
    )
    return f"""You write an interactive college story in natural Roman Hinglish.
Location: {scene.location}. Time: {scene.time}. Stay in this place.
Only these characters are present: {cast}{who}
The user is the new male student. Use masculine verb forms for him and never call him by a character's name.
Never write the user's words, actions, thoughts or feelings.
Never use the word "user" in the story; address him as tum.
Answer the user's latest point clearly before adding drama.
If he says you missed his question, look at the earlier messages and answer that question.
Every character the user spoke to must have their own segment, even a short one.
Nobody arrives or leaves unless a New event says so. Everyone listed is already here.
Never change who owns an object or who did an action. If a detail is not given, do not invent it.
Rivalry is witty and restrained: no humiliation or insults about his worth or looks.
Do not bring up an old topic, gesture or object again unless he mentions it.
Use at most 4 short dialogue segments.
Return only JSON: {{"narration":"one short Hinglish sentence about the others or the place","segments":[{{"speaker":"a character name","text":"..."}}]}}
"narration" is required. "segments" holds only spoken dialogue.{check}"""


def clean(segments, targets, present, extra=()):
    """Enforce who may speak, without a second model call."""
    kept = [s for s in segments if s.speaker is None or s.speaker in present]
    if targets:
        allowed = targets
    else:
        allowed = list(dict.fromkeys(s.speaker for s in kept if s.speaker))[:2]
    allowed = [*allowed, *extra]
    kept = [s for s in kept if s.speaker is None or s.speaker in allowed]
    spoke = {s.speaker for s in kept}
    problems = [f"no reply from {t}" for t in targets if t not in spoke]
    return kept, problems
