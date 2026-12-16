"""add prompt_caches table

Revision ID: 1c935643d416
Revises: 0001
Create Date: 2026-12-07 13:06:39.781232

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = '1c935643d416'
down_revision: Union[str, None] = '0001'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        'prompt_caches',
        sa.Column('prompt_hash', sa.String(length=64), nullable=False),
        sa.Column('task_type', sa.String(length=64), nullable=False),
        sa.Column('response_data', sa.Text(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.PrimaryKeyConstraint('prompt_hash'),
    )
    op.create_index('idx_task_prompt_hash', 'prompt_caches', ['task_type', 'prompt_hash'], unique=False)
    op.create_index(op.f('ix_prompt_caches_prompt_hash'), 'prompt_caches', ['prompt_hash'], unique=False)
    op.create_index(op.f('ix_prompt_caches_task_type'), 'prompt_caches', ['task_type'], unique=False)


def downgrade() -> None:
    op.drop_index(op.f('ix_prompt_caches_task_type'), table_name='prompt_caches')
    op.drop_index(op.f('ix_prompt_caches_prompt_hash'), table_name='prompt_caches')
    op.drop_index('idx_task_prompt_hash', table_name='prompt_caches')
    op.drop_table('prompt_caches')
