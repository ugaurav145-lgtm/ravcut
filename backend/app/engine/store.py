from app.db import query
from app.engine.state import Memory

IDS = {
    "Isha": "isha",
    "Meher": "meher",
    "Vivaan": "vivaan",
    "Kabir": "kabir",
    "Miss Sharma": "sharma",
}
NAMES = {v: k for k, v in IDS.items()}


def add_witnesses(memory_id, names):
  for name in names:
    query(
        "INSERT INTO character_knowledge (memory_id, character_id) SELECT m.id,"
        " CAST(:ch AS text) FROM memory_facts m WHERE CAST(m.id AS text) = :m"
        " AND NOT EXISTS (SELECT 1 FROM character_knowledge k WHERE k.memory_id"
        " = m.id AND k.character_id = CAST(:ch AS text)) RETURNING character_id",
        m=memory_id,
        ch=IDS[name],
    )


def save_fact(conversation_id, memory):
  rows = query(
      "INSERT INTO memory_facts (conversation_id, fact, keywords) VALUES"
      " (CAST(:c AS uuid), :f, :k) RETURNING CAST(id AS text) AS id",
      c=conversation_id,
      f=memory.text,
      k=memory.keywords,
  )
  add_witnesses(rows[0]["id"], memory.witnesses)
  return rows[0]["id"]


def load_facts(conversation_id):
  rows = query(
      "SELECT CAST(m.id AS text) AS id, m.fact, m.keywords, k.character_id FROM"
      " memory_facts m LEFT JOIN character_knowledge k ON k.memory_id = m.id"
      " WHERE m.conversation_id = CAST(:c AS uuid)",
      c=conversation_id,
  )
  facts = {}
  for row in rows:
    memory = facts.setdefault(
        row["id"], Memory(row["fact"], [], row["keywords"])
    )
    if row["character_id"]:
      memory.witnesses.append(NAMES[row["character_id"]])
  return facts


def save_relations(conversation_id, relations):
  for name, (love, hate) in relations.items():
    values = dict(c=conversation_id, ch=IDS[name], love=love, hate=hate)
    updated = query(
        "UPDATE relationships SET love = :love, hate = :hate WHERE"
        " conversation_id = CAST(:c AS uuid) AND character_id = :ch RETURNING"
        " character_id",
        **values,
    )
    if not updated:
      query(
          "INSERT INTO relationships (conversation_id, character_id, love,"
          " hate) VALUES (CAST(:c AS uuid), :ch, :love, :hate) RETURNING"
          " character_id",
          **values,
      )


def load_relations(conversation_id):
  rows = query(
      "SELECT character_id, love, hate FROM relationships WHERE conversation_id"
      " = CAST(:c AS uuid)",
      c=conversation_id,
  )
  return {NAMES[r["character_id"]]: (r["love"], r["hate"]) for r in rows}
