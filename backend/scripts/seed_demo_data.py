"""
Seed demo data for Phase 1 development and testing.
Creates sample POP stations, meter points, and 19 months of electricity readings
(matching the Jan 2025 - Jul 2026 range of the actual Excel report).

Usage:
    cd backend
    python scripts/seed_demo_data.py
"""
import sys
import os

# Allow imports from backend/app
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from datetime import date
from decimal import Decimal
import random
from app.db.session import SessionLocal
from app.db.base import Base
from app.db.session import engine
from app.models.pop_station import PopStation
from app.models.meter_point import MeterPoint
from app.models.electricity_reading import ElectricityReading

random.seed(42)  # Reproducible demo data

DEMO_STATIONS = [
    {"ma_pd": "DEMO_HN_001", "ten_pop": "HNIP050", "khu_vuc": "HT3", "province": "Hà Nội", "pop_type": "Indoor"},
    {"ma_pd": "DEMO_HN_002", "ten_pop": "HNIP260", "khu_vuc": "HT2", "province": "Hà Nội", "pop_type": "Outdoor"},
    {"ma_pd": "DEMO_HN_003", "ten_pop": "HNIP459", "khu_vuc": "HT4", "province": "Hà Nội", "pop_type": "Indoor"},
    {"ma_pd": "DEMO_HP_001", "ten_pop": "HPGP068", "khu_vuc": "HPG", "province": "Hải Phòng", "pop_type": "Outdoor"},
    {"ma_pd": "DEMO_HP_002", "ten_pop": "HPGVPGD", "khu_vuc": "HPG", "province": "Hải Phòng", "pop_type": "Văn Phòng"},
    {"ma_pd": "DEMO_BGG_001", "ten_pop": "BGGP001", "khu_vuc": "BGG", "province": "Bắc Giang", "pop_type": "Outdoor"},
    {"ma_pd": "DEMO_BGG_002", "ten_pop": "BGGM001", "khu_vuc": "BGG", "province": "Bắc Giang", "pop_type": "Metro"},
    {"ma_pd": "DEMO_QNH_001", "ten_pop": "QNHP059", "khu_vuc": "QNH", "province": "Quảng Ninh", "pop_type": "Outdoor"},
    {"ma_pd": "DEMO_TNN_001", "ten_pop": "TNNP047", "khu_vuc": "TNN", "province": "Thái Nguyên", "pop_type": "Outdoor"},
    {"ma_pd": "DEMO_SLA_001", "ten_pop": "SLAP006", "khu_vuc": "SLA", "province": "Sơn La", "pop_type": "Outdoor"},
]

# 19 months: Jan 2025 to Jul 2026
MONTHS = [
    date(2025, m, 1) for m in range(1, 13)
] + [
    date(2026, m, 1) for m in range(1, 8)
]

UNIT_PRICE = 1_987  # VND/kWh (approximate EVN rate)


def seed():
    print("Creating tables if not exist...")
    Base.metadata.create_all(bind=engine)

    with SessionLocal() as session:
        # Check if already seeded
        existing = session.execute(
            __import__('sqlalchemy').select(PopStation).where(PopStation.ma_pd.like("DEMO_%"))
        ).first()
        if existing:
            print("Demo data already exists. Skipping seed.")
            return

        print(f"Seeding {len(DEMO_STATIONS)} stations...")
        for s_data in DEMO_STATIONS:
            station = PopStation(**s_data)
            session.add(station)
        session.flush()  # Get IDs

        # Add one meter point per station
        all_stations = session.execute(
            __import__('sqlalchemy').select(PopStation).where(PopStation.ma_pd.like("DEMO_%"))
        ).scalars().all()

        print(f"Seeding meter points and {len(MONTHS)} months of readings per station...")
        for station in all_stations:
            meter = MeterPoint(
                station_id=station.id,
                ma_kh=f"KH_{station.ma_pd}",
                ma_diem_do=f"MD_{station.ma_pd}_001",
                dia_chi=f"Địa chỉ demo — {station.ten_pop}",
            )
            session.add(meter)
            session.flush()

            # Generate realistic electricity readings with seasonal variation
            base_kwh = random.randint(400, 2000)
            for month_date in MONTHS:
                # Seasonal: higher in summer (Apr-Sep), lower in winter
                seasonal = 1.0 + 0.3 * abs(month_date.month - 6) / 6 if month_date.month in range(4, 10) else 0.85
                kwh = Decimal(str(round(base_kwh * seasonal * random.uniform(0.9, 1.1))))
                cost = int(kwh * UNIT_PRICE)

                reading = ElectricityReading(
                    meter_point_id=meter.id,
                    reading_month=month_date,
                    kwh_consumed=kwh,
                    electricity_cost=cost,
                    data_source="seed_demo",
                    import_batch_id="seed_v1",
                )
                session.add(reading)

        session.commit()
        print("✅ Demo data seeded successfully.")
        print(f"  Stations: {len(DEMO_STATIONS)}")
        print(f"  Months per station: {len(MONTHS)} ({MONTHS[0]} to {MONTHS[-1]})")


if __name__ == "__main__":
    seed()
