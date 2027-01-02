from collections import namedtuple
from app.engine.selfmemory import remember_answer
from app.engine.state import relevant

S = namedtuple("S", "speaker text")
QUESTION = "Meher, tumhara favourite subject kya hai?"
PRESENT = ["Meher", "Isha"]


def test_first_answer_is_kept():
  saved = remember_answer(
      QUESTION, [S("Meher", "Philosophy.")], ["Meher"], PRESENT, []
  )
  assert len(saved) == 1 and "Philosophy" in saved[0].text
  assert relevant(saved, "favourite subject phir se batao") == saved
  again = remember_answer(
      QUESTION, [S("Meher", "Maths.")], ["Meher"], PRESENT, saved
  )
  assert again == []


def test_nothing_to_save():
  assert (
      remember_answer(
          "Meher, kya hua?", [S("Meher", "Kuch nahi.")], ["Meher"], PRESENT, []
      )
      == []
  )
  assert (
      remember_answer(
          QUESTION,
          [S("Meher", "Kyun pooch rahe ho?")],
          ["Meher"],
          PRESENT,
          [],
      )
      == []
  )
