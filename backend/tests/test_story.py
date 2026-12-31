from app.engine.director import Scene
from app.engine.state import Memory
from app.engine.story import NOTES_RETURNED, advance, overhear


def test_enter_and_leave():
    scene = Scene("canteen", "lunch", ["Isha", "Kabir"])
    scene, event = advance(scene, 3)
    assert "Miss Sharma" in scene.present and event.enter
    scene, _ = advance(scene, 5)
    assert "Kabir" not in scene.present


def test_overhear():
    memory = Memory("notes", ["Meher"])
    assert not overhear(memory, "maine notes ka kya kiya?", ["Isha"], NOTES_RETURNED)
    assert memory.witnesses == ["Meher"]
    assert overhear(memory, "notes wapas kiye the", ["Meher", "Isha"], NOTES_RETURNED)
    assert memory.witnesses == ["Meher", "Isha"]
