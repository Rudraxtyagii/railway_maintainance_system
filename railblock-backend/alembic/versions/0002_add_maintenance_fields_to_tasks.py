"""add maintenance fields to tasks

Revision ID: 0002_maintenance_fields
Revises: 0001_initial
Create Date: 2026-09-16 10:00:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = '0002_maintenance_fields'
down_revision: Union[str, None] = '0001_initial'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column('tasks', sa.Column('maintenance_type', sa.String(50), nullable=True, server_default='TRACK'))
    op.add_column('tasks', sa.Column('maintenance_subtype', sa.String(100), nullable=True))
    op.add_column('tasks', sa.Column('asset_condition', sa.String(50), nullable=True, server_default='PREVENTIVE'))
    op.add_column('tasks', sa.Column('priority_reasons', sa.JSON(), nullable=True, server_default='[]'))
    op.add_column('tasks', sa.Column('has_conflicts', sa.Boolean(), nullable=True, server_default=sa.text('false')))
    op.create_index('ix_tasks_maintenance_type', 'tasks', ['maintenance_type'])


def downgrade() -> None:
    op.drop_index('ix_tasks_maintenance_type', table_name='tasks')
    op.drop_column('tasks', 'has_conflicts')
    op.drop_column('tasks', 'priority_reasons')
    op.drop_column('tasks', 'asset_condition')
    op.drop_column('tasks', 'maintenance_subtype')
    op.drop_column('tasks', 'maintenance_type')
