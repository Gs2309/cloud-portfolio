"""Update project management fields

Revision ID: c4467be48e16
Revises: 4c3478752faf
Create Date: 2026-11-16 20:23:29.258434

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'c4467be48e16'
down_revision = '4c3478752faf'
branch_labels = None
depends_on = None



def upgrade():
    with op.batch_alter_table('projects', schema=None) as batch_op:
        batch_op.add_column(sa.Column('tech_stack', sa.Text(), nullable=True))
        batch_op.add_column(sa.Column('url', sa.String(length=255), nullable=True))
        batch_op.add_column(
            sa.Column(
                'is_active',
                sa.Boolean(),
                nullable=False,
                server_default=sa.true()
            )
        )

        batch_op.drop_column('live_url')
        batch_op.drop_column('is_featured')
        batch_op.drop_column('github_url')
        batch_op.drop_column('technologies')
        batch_op.drop_column('is_visible')




def downgrade():
    with op.batch_alter_table('projects', schema=None) as batch_op:
        batch_op.add_column(
            sa.Column('is_visible', sa.BOOLEAN(), nullable=False, server_default=sa.false())
        )
        batch_op.add_column(
            sa.Column('technologies', sa.TEXT(), nullable=True)
        )
        batch_op.add_column(
            sa.Column('github_url', sa.VARCHAR(length=255), nullable=True)
        )
        batch_op.add_column(
            sa.Column('is_featured', sa.BOOLEAN(), nullable=False, server_default=sa.false())
        )
        batch_op.add_column(
            sa.Column('live_url', sa.VARCHAR(length=255), nullable=True)
        )

        batch_op.drop_column('is_active')
        batch_op.drop_column('url')
        batch_op.drop_column('tech_stack')


    # ### end Alembic commands ###
