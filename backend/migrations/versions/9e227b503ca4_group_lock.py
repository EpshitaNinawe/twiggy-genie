"""Allow hosts to freeze a shared cart while reviewing."""

from alembic import op
import sqlalchemy as sa

revision = "9e227b503ca4"
down_revision = "0e630f3b99cd"


def upgrade():
    op.add_column(
        "carts", sa.Column("locked", sa.Boolean(), nullable=False, server_default=sa.false())
    )


def downgrade():
    op.drop_column("carts", "locked")
