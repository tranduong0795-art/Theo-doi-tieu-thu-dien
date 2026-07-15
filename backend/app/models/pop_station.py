from sqlalchemy import String, Boolean, Text, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime
from app.db.base import Base


class PopStation(Base):
    """
    POP (Point of Presence) station — a logical grouping of meter points.
    Each station corresponds to one EVN customer account (Ma PD).
    """
    __tablename__ = "pop_stations"

    id: Mapped[int] = mapped_column(primary_key=True)
    ma_pd: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    ten_pop: Mapped[str | None] = mapped_column(String(200), nullable=True)
    khu_vuc: Mapped[str | None] = mapped_column(String(20), nullable=True, index=True)
    province: Mapped[str | None] = mapped_column(String(100), nullable=True, index=True)
    pop_type: Mapped[str | None] = mapped_column(String(50), nullable=True, index=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    # Relationships
    meter_points: Mapped[list["MeterPoint"]] = relationship(
        back_populates="station", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<PopStation ma_pd={self.ma_pd!r} ten_pop={self.ten_pop!r}>"


# Import here to avoid circular imports
from app.models.meter_point import MeterPoint  # noqa: E402, F401
