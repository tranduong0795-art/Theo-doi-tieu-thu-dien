from sqlalchemy import String, Date, Numeric, DateTime, ForeignKey, func, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime, date
from decimal import Decimal
from app.db.base import Base


class ElectricityReading(Base):
    """
    Monthly electricity consumption reading for one meter point.
    kwh_consumed = None means 'Khong co du lieu' (data unavailable from EVN).
    Uniqueness: one reading per meter_point per month.
    """
    __tablename__ = "electricity_readings"
    __table_args__ = (
        UniqueConstraint("meter_point_id", "reading_month", name="uq_reading_meter_month"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    meter_point_id: Mapped[int] = mapped_column(
        ForeignKey("meter_points.id", ondelete="CASCADE"), nullable=False, index=True
    )
    reading_month: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    kwh_consumed: Mapped[Decimal | None] = mapped_column(Numeric(12, 2), nullable=True)
    electricity_cost: Mapped[int | None] = mapped_column(Numeric(15, 0), nullable=True)
    data_source: Mapped[str] = mapped_column(
        String(50), nullable=False, default="excel_import"
    )
    import_batch_id: Mapped[str | None] = mapped_column(String(100), nullable=True, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    # Relationships
    meter_point: Mapped["MeterPoint"] = relationship(back_populates="readings")

    def __repr__(self) -> str:
        return (
            f"<ElectricityReading meter_point_id={self.meter_point_id} "
            f"month={self.reading_month} kwh={self.kwh_consumed}>"
        )


from app.models.meter_point import MeterPoint  # noqa: E402, F401
