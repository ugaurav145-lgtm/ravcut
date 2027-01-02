from app.engine.followup import followup_note

ALL = ["Isha", "Meher"]
COMPLAINT = "Maine sawaal Meher se kiya tha, tumse nahi."


def test_finds_the_question():
  earlier = ["Meher, tumhara favourite subject kya hai?", "Isha, kya hua?"]
  assert "favourite subject" in followup_note(
      COMPLAINT, earlier, ["Meher"], ALL
  )


def test_no_question():
  note = followup_note(COMPLAINT, ["To Meher: haan"], ["Meher"], ALL)
  assert "which question" in note


def test_normal_message():
  assert followup_note("Meher, kya hua?", [], ["Meher"], ALL) == ""
