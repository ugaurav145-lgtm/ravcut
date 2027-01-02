import re
from app.engine.relations import part_for
from app.engine.state import Memory

PERSONAL = r"\b(?:favou?rite|pasandida)\s+(\w+)"


def remember_answer(question, segments, targets, present, memories):
  """Save a character's first answer to a 'favourite' question."""
  new = []
  for name in targets:
    match = re.search(PERSONAL, part_for(question, name), re.I)
    if not match:
      continue
    topic = match.group(1).lower()
    keywords = rf"\b(favou?rite|pasandida)\s+{topic}\b"
    known = any(
        m.keywords == keywords and m.text.startswith(f"{name} said")
        for m in memories
    )
    line = next((s.text for s in segments if s.speaker == name), "")
    if known or not line or line.rstrip().endswith("?"):
      continue
    new.append(
        Memory(
            f'{name} said about favourite {topic}: "{line}". '
            f"{name} must stay consistent with it",
            list(present),
            keywords,
        )
    )
  return new
