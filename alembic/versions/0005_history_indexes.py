"""Index match history filters."""

from alembic import op

revision = "0005"
down_revision = "0004"
branch_labels = None
depends_on = None


def upgrade() -> None:
    for name, columns in (
        ("ix_matches_player_one", ["player_one_id", "created_at"]),
        ("ix_matches_player_two", ["player_two_id", "created_at"]),
        ("ix_matches_mode_status", ["mode", "status", "created_at"]),
    ):
        op.create_index(name, "matches", columns)


def downgrade() -> None:
    for name in (
        "ix_matches_mode_status",
        "ix_matches_player_two",
        "ix_matches_player_one",
    ):
        op.drop_index(name, table_name="matches")
