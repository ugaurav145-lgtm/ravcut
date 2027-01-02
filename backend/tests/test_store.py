import uuid
from app.db import query
from app.engine import store
from app.engine.state import Memory


def new_conversation():
  user, conversation = str(uuid.uuid4()), str(uuid.uuid4())
  query("INSERT INTO users (id) VALUES (:u) RETURNING id", u=user)
  query(
      "INSERT INTO conversations (id, user_id, story_id) VALUES (CAST(:c AS"
      " uuid), :u, 'she-hates-me') RETURNING id",
      c=conversation,
      u=user,
  )
  return conversation


def test_memory_is_saved():
  c = new_conversation()
  memory_id = store.save_fact(c, Memory("notes returned", ["Meher"], "notes"))
  store.add_witnesses(memory_id, ["Meher", "Isha"])
  saved = store.load_facts(c)[memory_id]
  assert sorted(saved.witnesses) == ["Isha", "Meher"]
  assert saved.keywords == "notes"
  assert store.load_facts(new_conversation()) == {}


def test_relations_are_updated():
  c = new_conversation()
  store.save_relations(c, {"Isha": (0, 100)})
  store.save_relations(c, {"Isha": (1, 97)})
  assert store.load_relations(c) == {"Isha": (1, 97)}
