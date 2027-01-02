import json
from app.db import query
from app.engine.director import Scene


def save_progress(conversation_id, scene, turn, seen, day=1):
    state = json.dumps({"time": scene.time, "present": scene.present, "turn": turn, "seen": seen[-5:]})
    values = dict(c=conversation_id, d=day, place=scene.location, s=state)
    updated = query(
        "UPDATE story_progress SET day = :d, location = :place, "
        "scene = CAST(:s AS jsonb) "
        "WHERE conversation_id = CAST(:c AS uuid) RETURNING day",
        **values)
    if not updated:
        query(
            "INSERT INTO story_progress (conversation_id, day, location, scene) "
            "VALUES (CAST(:c AS uuid), :d, :place, CAST(:s AS jsonb)) RETURNING day",
            **values)


def load_progress(conversation_id):
    rows = query(
        "SELECT day, location, scene FROM story_progress "
        "WHERE conversation_id = CAST(:c AS uuid)",
        c=conversation_id)
    if not rows:
        return None
    state = rows[0]["scene"]
    if isinstance(state, str):
        state = json.loads(state)
    scene = Scene(rows[0]["location"], state["time"], state["present"])
    seen = [tuple(item) for item in state["seen"]]
    return scene, state["turn"], seen, rows[0]["day"]
