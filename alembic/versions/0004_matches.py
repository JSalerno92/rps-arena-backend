"""Add matches, rounds and scoped idempotency keys."""

import sqlalchemy as sa
from alembic import op

revision = "0004"
down_revision = "0003"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "matches",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column(
            "player_one_id", sa.Uuid(), sa.ForeignKey("players.id"), nullable=False
        ),
        sa.Column("player_two_id", sa.Uuid(), sa.ForeignKey("players.id")),
        sa.Column("mode", sa.String(16), nullable=False),
        sa.Column("status", sa.String(16), nullable=False),
        sa.Column("winner", sa.String(16)),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("completed_at", sa.DateTime(timezone=True)),
        sa.CheckConstraint("mode in ('pve','pvp')"),
        sa.CheckConstraint(
            "(mode = 'pve' and player_two_id is null) or "
            "(mode = 'pvp' and player_two_id is not null "
            "and player_one_id <> player_two_id)"
        ),
        sa.CheckConstraint(
            "(status = 'in_progress' and winner is null "
            "and completed_at is null) or "
            "(status = 'completed' and winner is not null "
            "and winner in ('player_one','player_two') "
            "and completed_at is not null)"
        ),
    )
    op.create_table(
        "rounds",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("match_id", sa.Uuid(), sa.ForeignKey("matches.id"), nullable=False),
        sa.Column("round_number", sa.Integer(), nullable=False),
        sa.Column("player_one_choice", sa.String(16), nullable=False),
        sa.Column("player_two_choice", sa.String(16), nullable=False),
        sa.Column("result", sa.String(16), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("match_id", "round_number"),
        sa.CheckConstraint("round_number > 0"),
        sa.CheckConstraint("player_one_choice in ('rock','paper','scissors')"),
        sa.CheckConstraint("player_two_choice in ('rock','paper','scissors')"),
        sa.CheckConstraint("result in ('player_one','player_two','draw')"),
    )
    op.create_table(
        "match_keys",
        sa.Column("scope", sa.String(64), primary_key=True),
        sa.Column("key", sa.Uuid(), primary_key=True),
        sa.Column("request", sa.JSON(), nullable=False),
        sa.Column("response", sa.JSON(), nullable=False),
    )


def downgrade() -> None:
    op.drop_table("match_keys")
    op.drop_table("rounds")
    op.drop_table("matches")
