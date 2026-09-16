"""add priority governance fields to tasks

Revision ID: 0003_priority_gov
Revises: 0002_maintenance_fields
Create Date: 2026-09-16 19:55:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = '0003_priority_gov'
down_revision: Union[str, None] = '0002_maintenance_fields'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column('tasks', sa.Column('priority_band', sa.String(30), nullable=True))
    op.add_column('tasks', sa.Column('priority_rationale', sa.Text(), nullable=True))
    op.add_column('tasks', sa.Column('priority_breakdown', sa.JSON(), nullable=True))
    op.add_column('tasks', sa.Column('priority_calculated_at', sa.DateTime(timezone=True), nullable=True))
    op.add_column('tasks', sa.Column('priority_engine_version', sa.String(20), nullable=True))


def downgrade() -> None:
    op.drop_column('tasks', 'priority_engine_version')
    op.drop_column('tasks', 'priority_calculated_at')
    op.drop_column('tasks', 'priority_breakdown')
    op.drop_column('tasks', 'priority_rationale')
    op.drop_column('tasks', 'priority_band')
