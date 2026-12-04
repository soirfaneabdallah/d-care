# Fichier : backend/migrations/versions/8d1c6f4a92b7_add_account_login_lockout.py

"""Add account login lockout fields."""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "8d1c6f4a92b7"
down_revision: Union[str, None] = "7027d79885c3"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "users",
        sa.Column(
            "failed_login_attempts",
            sa.Integer(),
            nullable=False,
            server_default="0",
        ),
    )
    op.add_column(
        "users",
        sa.Column(
            "locked_until",
            sa.DateTime(timezone=True),
            nullable=True,
        ),
    )


def downgrade() -> None:
    op.drop_column("users", "locked_until")
    op.drop_column("users", "failed_login_attempts")
