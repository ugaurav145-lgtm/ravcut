from alembic import op

revision = "0001"
down_revision = None
CONV = "conversation_id uuid NOT NULL REFERENCES conversations ON DELETE CASCADE"

TABLES = {
    "users": "id text PRIMARY KEY, created_at timestamptz DEFAULT now()",
    "stories": "id text PRIMARY KEY, title text NOT NULL",
    "characters": "id text PRIMARY KEY, story_id text NOT NULL REFERENCES stories, name text NOT NULL",
    "conversations": """id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
        user_id text NOT NULL REFERENCES users ON DELETE CASCADE,
        story_id text NOT NULL REFERENCES stories,
        UNIQUE (user_id, story_id)""",
    "story_progress": f"""{CONV}, day int NOT NULL DEFAULT 1,
        location text NOT NULL DEFAULT '', scene jsonb NOT NULL DEFAULT '{{}}',
        PRIMARY KEY (conversation_id)""",
    "messages": f"""id bigserial PRIMARY KEY, {CONV}, client_id uuid,
        role text NOT NULL CHECK (role IN ('user','assistant')),
        content text NOT NULL, created_at timestamptz DEFAULT now(),
        UNIQUE (conversation_id, client_id)""",
    "memory_facts": f"id bigserial PRIMARY KEY, {CONV}, fact text NOT NULL",
    "story_events": f"id bigserial PRIMARY KEY, {CONV}, description text NOT NULL, day int NOT NULL",
    "character_knowledge": """memory_id bigint REFERENCES memory_facts ON DELETE CASCADE,
        character_id text REFERENCES characters,
        PRIMARY KEY (memory_id, character_id)""",
    "relationships": f"""{CONV}, character_id text REFERENCES characters,
        love int NOT NULL DEFAULT 0 CHECK (love BETWEEN 0 AND 100),
        hate int NOT NULL DEFAULT 100 CHECK (hate BETWEEN 0 AND 100),
        PRIMARY KEY (conversation_id, character_id)""",
}


def upgrade():
    for name, columns in TABLES.items():
        op.execute(f"CREATE TABLE {name} ({columns})")
    op.execute("INSERT INTO stories VALUES ('she-hates-me', 'She Hates Me')")
    for key, name in [
        ("isha", "Isha"),
        ("meher", "Meher"),
        ("vivaan", "Vivaan"),
        ("kabir", "Kabir"),
        ("sharma", "Miss Sharma"),
    ]:
        op.execute(f"INSERT INTO characters VALUES ('{key}', 'she-hates-me', '{name}')")


def downgrade():
    for name in reversed(list(TABLES)):
        op.execute(f"DROP TABLE {name}")
