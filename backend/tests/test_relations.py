from app.engine.relations import react
from app.engine.story import NOTES_RETURNED, overhear
from app.engine.state import Memory


def test_apology_counts_once():
    relations, seen = {"Isha": (0, 100)}, []
    react("Sorry Isha", ["Isha"], relations, seen)
    react("Sorry Isha", ["Isha"], relations, seen)
    assert relations["Isha"] == (1, 97)


def test_insult_and_refusal():
    relations = {"Kabir": (30, 0), "Isha": (0, 100)}
    react("chup kar", ["Kabir"], relations, [])
    react("sorry nahi bolunga", ["Isha"], relations, [])
    assert relations == {"Kabir": (27, 3), "Isha": (0, 100)}


def test_each_target_gets_own_part():
    relations = {"Meher": (10, 20), "Isha": (0, 100)}
    react("To Meher: thanks. To Isha: chup raho", ["Meher", "Isha"], relations, [])
    assert relations == {"Meher": (12, 18), "Isha": (0, 100)}


def test_thanks_for_notes_is_overheard():
    memory = Memory("notes", ["Meher"])
    line = "thank you kal ke notes ke liye. Time par mil gaye the."
    assert overhear(memory, line, ["Meher", "Isha"], NOTES_RETURNED)
