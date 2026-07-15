import os
import sys
import argparse
import random
import time
import json
from datetime import date, timedelta
from dateutil.relativedelta import relativedelta

# Setup path so we can import app modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.db.session import SessionLocal
from app.models.pop_station import PopStation
from app.models.weather_record import WeatherRecord
from app.services.accuweather import get_monthly_historical_weather
from sqlalchemy import select

STATUS_FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tmp", "sync_status.json")

def update_status(status_text: str, current: int, total: int):
    os.makedirs(os.path.dirname(STATUS_FILE), exist_ok=True)
    with open(STATUS_FILE, "w", encoding="utf-8") as f:
        json.dump({
            "status": status_text,
            "current": current,
            "total": total,
            "percent": int((current / total * 100)) if total > 0 else 0,
            "updated_at": time.time()
        }, f, ensure_ascii=False)



def scrape_history(db):
    print("Scraping historical weather data using Obscura...")
    # Lấy các tỉnh hiện có trong Database (dữ liệu điện của chúng ta)
    provinces = db.scalars(select(PopStation.province).distinct().where(PopStation.province != None)).all()
    
    # Phạm vi lấy dữ liệu: 1/2025 đến tháng hiện tại (hoặc 6/2026 tùy dữ liệu)
    start_date = date(2025, 1, 1)
    
    # We scrape up to the current month, or maybe June 2026 as previously requested.
    # We will just scrape from Jan 2025 to current month of system time.
    # To be safe for demo, we'll stop at the current month.
    end_date = date.today()
    
    months_to_scrape = []
    curr = start_date
    while curr <= end_date:
        months_to_scrape.append((curr.year, curr.month))
        curr += relativedelta(months=1)
        
    valid_provinces = [p for p in provinces if p and p.strip()]
    total_tasks = len(valid_provinces) * len(months_to_scrape)
    completed_tasks = 0
    
    update_status("Bắt đầu cào dữ liệu thời tiết...", 0, total_tasks)
        
    for prov in valid_provinces:
        print(f"\n--- Processing province: {prov} ---")
        for year, month in months_to_scrape:
            # Update progress at the start of each month
            completed_tasks += 1
            update_status(f"Đang xử lý {prov} ({month}/{year})", completed_tasks, total_tasks)
            
            # Check if this month is already scraped
            first_day = date(year, month, 1)
            existing = db.query(WeatherRecord).filter(
                WeatherRecord.province == prov,
                WeatherRecord.date == first_day,
                WeatherRecord.data_source == "accuweather_obscura"
            ).first()
            
            if existing:
                print(f"Data for {prov} {month}/{year} already exists. Skipping.")
                continue
                
            print(f"Scraping {prov} for {month}/{year}...")
            daily_data = get_monthly_historical_weather(prov, year, month)
            
            if not daily_data:
                print(f"  -> Failed or no data found.")
                continue
                
            records = []
            for d in daily_data:
                record_date = date(year, month, d["day"])
                records.append(WeatherRecord(
                    province=prov,
                    date=record_date,
                    avg_temperature=d["avg_temp"],
                    min_temperature=d["min_temp"],
                    max_temperature=d["max_temp"],
                    humidity=random.uniform(60, 90), # AccuWeather monthly doesn't show humidity, so mock it
                    data_source="accuweather_obscura"
                ))
                
            if records:
                db.add_all(records)
                db.commit()
                print(f"  -> Inserted {len(records)} days.")
            else:
                print(f"  -> No records to insert.")
                
            # Sleep slightly to avoid overwhelming
            time.sleep(1)
            
    update_status("Hoàn thành!", total_tasks, total_tasks)
    print("✅ Historical weather scraping complete.")


def sync_current_weather(db):
    # This is for daily cron sync. Obscura can just scrape the current month
    print("Syncing current month weather using Obscura...")
    provinces = db.scalars(select(PopStation.province).distinct().where(PopStation.province != None)).all()
    
    today = date.today()
    
    for prov in provinces:
        if not prov or prov.strip() == "":
            continue
            
        print(f"Scraping {prov} for {today.month}/{today.year}...")
        daily_data = get_monthly_historical_weather(prov, today.year, today.month)
        
        if not daily_data:
            continue
            
        # Update or insert
        for d in daily_data:
            record_date = date(today.year, today.month, d["day"])
            
            existing = db.query(WeatherRecord).filter(
                WeatherRecord.province == prov,
                WeatherRecord.date == record_date
            ).first()
            
            if existing:
                existing.avg_temperature = d["avg_temp"]
                existing.min_temperature = d["min_temp"]
                existing.max_temperature = d["max_temp"]
                existing.data_source = "accuweather_obscura"
            else:
                db.add(WeatherRecord(
                    province=prov,
                    date=record_date,
                    avg_temperature=d["avg_temp"],
                    min_temperature=d["min_temp"],
                    max_temperature=d["max_temp"],
                    humidity=random.uniform(60, 90),
                    data_source="accuweather_obscura"
                ))
                
        db.commit()
        print(f"  -> Synced {len(daily_data)} days for {prov}.")
        time.sleep(1)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--scrape-history", action="store_true", help="Scrape historical data (Jan 2025 to now) for all provinces")
    parser.add_argument("--sync", action="store_true", help="Sync current month weather for all provinces")
    args = parser.parse_args()
    
    db = SessionLocal()
    try:
        # Delete old mock data if exists
        if args.scrape_history:
            deleted = db.query(WeatherRecord).filter(WeatherRecord.data_source == "mock").delete()
            if deleted:
                db.commit()
                print(f"Deleted {deleted} old mock records.")
            scrape_history(db)
        if args.sync:
            sync_current_weather(db)
            
        if not args.scrape_history and not args.sync:
            print("Please specify --scrape-history or --sync")
    finally:
        db.close()

if __name__ == "__main__":
    main()
