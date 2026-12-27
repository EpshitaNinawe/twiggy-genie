"""Private, ordered chat transcripts for browser accounts."""

from alembic import op
import sqlalchemy as sa

revision = "34d1bd719aac"
down_revision = "9e227b503ca4"


def upgrade():
    op.create_table(
        "conversations",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("owner", sa.String(), sa.ForeignKey("users.id"), nullable=False, index=True),
        sa.Column("title", sa.String(90), nullable=False),
        sa.Column("updated", sa.Integer(), nullable=False),
        sa.Column("version", sa.Integer(), nullable=False),
        sa.Column("context", sa.JSON(), nullable=False),
    )
    op.create_table(
        "chat_turns",
        sa.Column(
            "conversation",
            sa.String(),
            sa.ForeignKey("conversations.id", ondelete="CASCADE"),
            primary_key=True,
        ),
        sa.Column("position", sa.Integer(), primary_key=True),
        sa.Column("created", sa.Integer(), nullable=False),
        sa.Column("message", sa.String(), nullable=False),
        sa.Column("reply", sa.String(), nullable=False),
        sa.Column("notes", sa.JSON(), nullable=False),
    )


def downgrade():
    op.drop_table("chat_turns")
    op.drop_table("conversations")
