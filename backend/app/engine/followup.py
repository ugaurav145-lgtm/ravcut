import re
from app.engine.director import resolve
from app.engine.relations import part_for

COMPLAINT = r"\bsawaa?l\b.*\bse\b.*\b(kiya|pucha|poocha)\b|\bse\s+(pucha|poocha)\s+tha\b"
QUESTION = r"\?|\b(kya|kyu|kyun|kaun\w*|kab|kahan|kaise|kitn\w+)\b"


def followup_note(text, earlier, targets, present):
  """Tell the model which question the user is repeating."""
  if not targets or not re.search(COMPLAINT, text, re.I):
    return ""
  name = targets[0]
  for old in reversed(earlier):
    if re.search(COMPLAINT, old, re.I) or name not in resolve(old, present):
      continue
    part = part_for(old, name).strip()
    if re.search(QUESTION, part, re.I):
      return (
          f'\nHe is repeating his question. He had asked {name}: "{part}". '
          f"{name} must answer exactly that, directly, in the first sentence."
      )
  return (
      f"\nThere is no earlier question from him to {name}. "
      f"{name} must honestly ask which question he means."
  )
