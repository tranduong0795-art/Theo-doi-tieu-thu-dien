from sqlalchemy import Column, Integer, String, Date, Float
from app.db.base import Base

class WeatherRecord(Base):
    __tablename__ = "weather_records"

    id = Column(Integer, primary_key=True, index=True)
    province = Column(String, index=True, nullable=False)
    date = Column(Date, index=True, nullable=False)
    avg_temperature = Column(Float, nullable=True)
    min_temperature = Column(Float, nullable=True)
    max_temperature = Column(Float, nullable=True)
    humidity = Column(Float, nullable=True)
    data_source = Column(String, default="accuweather")
