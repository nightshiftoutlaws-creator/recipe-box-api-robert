"""add prep_time_minutes to recipes

Revision ID: 150306c3c90e
Revises: e8df1af92f07
Create Date: 2026-12-06 09:53:57.110838

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '150306c3c90e'
down_revision = 'e8df1af92f07'
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table('recipes', schema=None) as batch_op:
        batch_op.add_column(
            sa.Column('prep_time_minutes', sa.Integer(), nullable=True)
        )


def downgrade():
    with op.batch_alter_table('recipes', schema=None) as batch_op:
        batch_op.drop_column('prep_time_minutes')
