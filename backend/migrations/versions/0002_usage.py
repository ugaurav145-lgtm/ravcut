from alembic import op

revision = "0002"
down_revision = "0001"


def upgrade():
    op.execute(
        """CREATE TABLE usage_log (
        id bigserial PRIMARY KEY,
        user_id text NOT NULL REFERENCES users ON DELETE CASCADE,
        model text NOT NULL,
        input_tokens int NOT NULL,
        output_tokens int NOT NULL,
        cost_usd numeric,
        ok boolean NOT NULL,
        created_at timestamptz DEFAULT now())"""
    )


def downgrade():
    op.execute("DROP TABLE usage_log")
