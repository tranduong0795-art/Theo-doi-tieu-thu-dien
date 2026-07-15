"""Initial schema: pop_stations, meter_points, electricity_readings

Revision ID: 0001
Revises: 
Create Date: 2026-07-13

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = "0001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # --- pop_stations ---
    op.create_table(
        "pop_stations",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("ma_pd", sa.String(length=50), nullable=False),
        sa.Column("ten_pop", sa.String(length=200), nullable=True),
        sa.Column("khu_vuc", sa.String(length=20), nullable=True),
        sa.Column("province", sa.String(length=100), nullable=True),
        sa.Column("pop_type", sa.String(length=50), nullable=True),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("ma_pd", name="uq_pop_stations_ma_pd"),
    )
    op.create_index("ix_pop_stations_ma_pd", "pop_stations", ["ma_pd"])
    op.create_index("ix_pop_stations_khu_vuc", "pop_stations", ["khu_vuc"])
    op.create_index("ix_pop_stations_province", "pop_stations", ["province"])
    op.create_index("ix_pop_stations_pop_type", "pop_stations", ["pop_type"])

    # --- meter_points ---
    op.create_table(
        "meter_points",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("station_id", sa.Integer(), nullable=False),
        sa.Column("ma_kh", sa.String(length=50), nullable=True),
        sa.Column("ma_diem_do", sa.String(length=50), nullable=True),
        sa.Column("dia_chi", sa.Text(), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["station_id"],
            ["pop_stations.id"],
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_meter_points_station_id", "meter_points", ["station_id"])
    op.create_index("ix_meter_points_ma_diem_do", "meter_points", ["ma_diem_do"])

    # --- electricity_readings ---
    op.create_table(
        "electricity_readings",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("meter_point_id", sa.Integer(), nullable=False),
        sa.Column("reading_month", sa.Date(), nullable=False),
        sa.Column("kwh_consumed", sa.Numeric(precision=12, scale=2), nullable=True),
        sa.Column("electricity_cost", sa.Numeric(precision=15, scale=0), nullable=True),
        sa.Column("data_source", sa.String(length=50), nullable=False),
        sa.Column("import_batch_id", sa.String(length=100), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["meter_point_id"],
            ["meter_points.id"],
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "meter_point_id", "reading_month", name="uq_reading_meter_month"
        ),
    )
    op.create_index(
        "ix_electricity_readings_meter_point_id",
        "electricity_readings",
        ["meter_point_id"],
    )
    op.create_index(
        "ix_electricity_readings_reading_month",
        "electricity_readings",
        ["reading_month"],
    )
    op.create_index(
        "ix_electricity_readings_import_batch_id",
        "electricity_readings",
        ["import_batch_id"],
    )


def downgrade() -> None:
    op.drop_table("electricity_readings")
    op.drop_table("meter_points")
    op.drop_table("pop_stations")
