from alembic import op
import sqlalchemy as sa

revision = "002"
down_revision = "001"


def upgrade():
    op.create_table(
        "disciplines",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("code", sa.String(40), nullable=False, unique=True),
        sa.Column("title", sa.String(250), nullable=False),
        sa.Column("credits", sa.Integer(), nullable=False),
    )
    op.create_index("ix_disciplines_code", "disciplines", ["code"], unique=True)
    op.create_index("ix_disciplines_title", "disciplines", ["title"])

    op.create_table(
        "curriculum_items",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("group_id", sa.Integer(), sa.ForeignKey("groups.id", ondelete="RESTRICT"), nullable=False),
        sa.Column(
            "discipline_id",
            sa.Integer(),
            sa.ForeignKey("disciplines.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column("semester", sa.Integer(), nullable=False),
        sa.Column("control_type", sa.String(20), nullable=False),
        sa.UniqueConstraint("group_id", "discipline_id", "semester", name="uq_curriculum_group_disc_sem"),
    )
    op.create_index("ix_curriculum_items_semester", "curriculum_items", ["semester"])


def downgrade():
    op.drop_table("curriculum_items")
    op.drop_table("disciplines")
