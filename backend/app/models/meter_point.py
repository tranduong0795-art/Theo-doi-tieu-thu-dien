from sqlalchemy import String, Boolean, Text, DateTime, ForeignKey, func, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime
from app.db.base import Base


class MeterPoint(Base):
    """
    Individual electricity meter (diem do dem).
    One PopStation can have multiple meter points.
    """
    __tablename__ = "meter_points"
    __table_args__ = (
        Index("ix_meter_points_ma_diem_do", "ma_diem_do"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    station_id: Mapped[int] = mapped_column(
        ForeignKey("pop_stations.id", ondelete="CASCADE"), nullable=False, index=True
    )
    ma_kh: Mapped[str | None] = mapped_column(String(50), nullable=True)
    ma_diem_do: Mapped[str | None] = mapped_column(String(50), nullable=True)
    dia_chi: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    station: Mapped["PopStation"] = relationship(back_populates="meter_points")
    readings: Mapped[list["ElectricityReading"]] = relationship(
        back_populates="meter_point", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<MeterPoint ma_diem_do={self.ma_diem_do!r} dia_chi={self.dia_chi!r}>"


from app.models.electricity_reading import ElectricityReading  # noqa: E402, F401
from app.models.pop_station import PopStation  # noqa: E402, F401
