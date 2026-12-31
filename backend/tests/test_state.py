from app.engine.state import Memory, change, knowledge_block, relationship_block


def test_change_is_limited():
    assert change(0, 50) == 3
    assert change(0, -5) == 0
    assert change(99, 3) == 100


def test_knowledge_boundary():
    memories = [Memory("notes returned", ["Meher"]), Memory("secret", ["Kabir"])]
    text = knowledge_block(memories, ["Meher", "Isha"])
    assert "notes returned (known only to: Meher)" in text
    assert "secret" not in text


def test_relationship_only_present():
    text = relationship_block({"Isha": (0, 100), "Kabir": (5, 0)}, ["Isha"])
    assert "Isha" in text and "Kabir" not in text
