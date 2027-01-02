import uuid
from app.db import query
from app.engine.director import Scene
from app.engine.progress import load_progress, save_progress


def new_conversation():
    user, conversation = str(uuid.uuid4()), str(uuid.uuid4())
    query("INSERT INTO users (id) VALUES (:u) RETURNING id", u=user)
    query(
        "INSERT INTO conversations (id, user_id, story_id) "
        "VALUES (CAST(:c AS uuid), :u, 'she-hates-me') RETURNING id",
        c=conversation, u=user)
    return conversation


def test_scene_is_saved_and_updated():
    c = new_conversation()
    assert load_progress(c) is None
    save_progress(c, Scene("canteen", "lunch", ["Isha", "Kabir"]), 1, [])
    save_progress(c, Scene("library", "evening", ["Isha"]), 2, [("Isha", "apology")], day=3)
    scene, turn, seen, day = load_progress(c)
    assert (scene.location, scene.time, scene.present) == ("library", "evening", ["Isha"])
    assert (turn, seen, day) == (2, [("Isha", "apology")], 3)
