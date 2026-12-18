from alembic import op
import sqlalchemy as sa

revision = "004"
down_revision = "003"


def upgrade():
    with op.batch_alter_table("grades") as batch:
        batch.add_column(sa.Column("comment", sa.String(300), nullable=True))


def downgrade():
    with op.batch_alter_table("grades") as batch:
        batch.drop_column("comment")
