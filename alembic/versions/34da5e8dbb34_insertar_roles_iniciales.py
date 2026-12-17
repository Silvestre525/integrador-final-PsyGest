"""insertar roles iniciales

Revision ID: 34da5e8dbb34
Revises: 159d80c41dd0
Create Date: 2026-12-16 19:32:36.653256

"""
import sqlalchemy as sa
from alembic import op

revision = "34da5e8dbb34"
down_revision = "159d80c41dd0"
branch_labels = None
depends_on = None

roles = sa.table("roles", sa.column("nombre", sa.String(50)))
nombres_iniciales = ("profesional", "administrador")


def upgrade() -> None:
    op.bulk_insert(roles, [{"nombre": nombre} for nombre in nombres_iniciales])


def downgrade() -> None:
    # Si hay usuarios asociados, la FK bloquea la reversión sin borrar datos.
    op.execute(
        roles.delete().where(
            roles.c.nombre.in_([op.inline_literal(nombre) for nombre in nombres_iniciales])
        )
    )
