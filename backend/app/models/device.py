from sqlalchemy import String, Integer, Float, Boolean, DateTime, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime
from app.db.base import Base


class Device(Base):
    """
    Physical equipment installed at a PopStation (e.g. Air Conditioner, Rectifier).
    Used to estimate expected power consumption.
    """
    __tablename__ = "devices"

    id: Mapped[int] = mapped_column(primary_key=True)
    station_id: Mapped[int] = mapped_column(
        ForeignKey("pop_stations.id", ondelete="CASCADE"), nullable=False, index=True
    )
    device_type: Mapped[str] = mapped_column(String(50), nullable=False) # e.g. 'Air Conditioner', 'Rectifier', 'Fan'
    model_name: Mapped[str | None] = mapped_column(String(100), nullable=True)
    capacity_w: Mapped[float] = mapped_column(Float, nullable=False, default=0.0) # Power capacity in Watts
    quantity: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    # Relationship to PopStation
    station = relationship("PopStation", backref="devices")

    def __repr__(self) -> str:
        return f"<Device {self.device_type} ({self.capacity_w}W x {self.quantity}) at Station {self.station_id}>"
