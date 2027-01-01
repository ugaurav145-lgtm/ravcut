import re
from dataclasses import dataclass, replace
from app.engine.state import Memory

NOTES_RETURNED = (r"\bnotes?\b", r"\b(wapas|wapis|return\w*|mil\s+ga\w+|thank\w*|shukriya)\b")


@dataclass
class Event:
    turn: int
    description: str
    enter: tuple = ()
    leave: tuple = ()
    topic: str = ""


EVENTS = [
    Event(3, "Miss Sharma walks into the canteen looking for the project list", enter=("Miss Sharma",), topic=r"project|\blist\b"),
    Event(5, "Kabir gets a phone call and leaves the canteen", leave=("Kabir",)),
]


def advance(scene, turn, events=EVENTS):
    event = next((e for e in events if e.turn == turn), None)
    if not event:
        return scene, None
    present = [n for n in scene.present if n not in event.leave]
    present += [n for n in event.enter if n not in present]
    return replace(scene, present=present), event


def overhear(memory, line, present, patterns):
    """If a fact is said aloud, everyone present now knows it."""
    said = all(re.search(p, line, re.I) for p in patterns)
    if said:
        memory.witnesses += [n for n in present if n not in memory.witnesses]
    return said


def story_facts():
  return [
      Memory(
          "The user returned Meher's notes yesterday", ["Meher"], r"\bnotes?\b"
      ),
      Memory(
          "Today Vivaan flipped the name badge worn by the new student (the one"
          " you call tum) upside down. It is the student's badge, nobody"
          " else's",
          ["Vivaan"],
          r"\bbadge\b",
      ),
  ]
