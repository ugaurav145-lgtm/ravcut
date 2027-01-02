from alembic import op

revision = "0003"
down_revision = "0002"
branch_labels = None
depends_on = None


def upgrade():
  op.execute(
      "ALTER TABLE memory_facts ADD COLUMN keywords text NOT NULL DEFAULT ''"
  )


def downgrade():
  op.execute("ALTER TABLE memory_facts DROP COLUMN keywords")
