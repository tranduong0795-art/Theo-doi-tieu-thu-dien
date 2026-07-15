import os
import sys
import argparse
import pandas as pd
from datetime import date
from decimal import Decimal
from sqlalchemy import delete

# Setup path so we can import app modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.db.session import SessionLocal
from app.models.pop_station import PopStation
from app.models.meter_point import MeterPoint
from app.models.electricity_reading import ElectricityReading
from app.services.khu_vuc_mapping import resolve_province, normalize_pop_type

def parse_decimal(val) -> Decimal | None:
    """Parse a value to Decimal, return None if invalid/'Không có dữ liệu'/NaN."""
    if pd.isna(val):
        return None
    
    val_str = str(val).strip()
    if val_str.lower() in ["không có dữ liệu", "nan", "", "none"]:
        return None
        
    try:
        # Remove commas if any (e.g., 1,234.56 -> 1234.56)
        val_clean = val_str.replace(",", "")
        return Decimal(val_clean)
    except Exception:
        return None

def import_excel_data(file_path: str):
    print(f"Loading Excel file: {file_path}")
    print("Reading sheet 'Tổng hợp'...")
    
    df = pd.read_excel(file_path, sheet_name="Tổng hợp")
    
    # Filter rows: Prefer "Tổng cộng". If a meter doesn't have "Tổng cộng", include other rows (e.g. "Khung giờ bình thường")
    df['Mã PD'] = df['Mã PD'].astype(str).str.strip()
    df['Mã KH'] = df['Mã KH'].astype(str).str.strip().replace('nan', '')
    df['Mã điểm đo đếm'] = df['Mã điểm đo đếm'].astype(str).str.strip().replace('nan', '')
    
    def get_meter_key(row):
        pd_val = row['Mã PD']
        pop_val = str(row.get('Tên POP', '')).strip()
        md_val = row['Mã điểm đo đếm']
        kh_val = row['Mã KH']
        if not md_val:
            md_val = kh_val if kh_val else pd_val
        return f"{pd_val}_{pop_val}_{md_val}"
        
    df['meter_key'] = df.apply(get_meter_key, axis=1)
    
    df_tong = df.copy()
    print(f"Rows after applying filtering logic: {len(df_tong)}")
    
    # Months to extract
    months = []
    for y in [2025, 2026]:
        for m in range(1, 13):
            if y == 2026 and m > 7:
                continue
            months.append({
                "year": y,
                "month": m,
                "date_obj": date(y, m, 1),
                "kwh_col": f"Sản lượng {m}/{y}",
                "cost_col": f"Thành tiền {m}/{y}"
            })
            
    db = SessionLocal()
    
    # Clear existing data (fresh import)
    print("Clearing existing records to perform a clean import...")
    db.execute(delete(ElectricityReading))
    db.execute(delete(MeterPoint))
    db.execute(delete(PopStation))
    db.commit()
    
    stations = {}       # f"{ma_pd}_{ten_pop}_{raw_pop_type}" -> PopStation
    meter_points = {}   # meter_key -> MeterPoint
    readings = []       # list of ElectricityReading
    
    print("Parsing data rows...")
    for idx, row in df.iterrows():
        ma_pd = str(row.get('Mã PD', '')).strip()
        ten_pop = str(row.get('Tên POP', '')).strip() if not pd.isna(row.get('Tên POP')) else ''
        raw_pop_type = str(row.get('Loại POP', '')).strip() if not pd.isna(row.get('Loại POP')) else ''
        if not ma_pd or pd.isna(row.get('Mã PD')) or ma_pd.lower() == 'nan':
            continue # Skip invalid rows
            
        station_key = f"{ma_pd}_{ten_pop}_{raw_pop_type}"
        # --- 1. PopStation ---
        if station_key not in stations:
            raw_khu_vuc = str(row.get('Khu Vuc', '')).strip() if not pd.isna(row.get('Khu Vuc')) else None
            
            station = PopStation(
                ma_pd=ma_pd,
                ten_pop=ten_pop if ten_pop else None,
                khu_vuc=raw_khu_vuc,
                province=resolve_province(raw_khu_vuc),
                pop_type=normalize_pop_type(raw_pop_type if raw_pop_type else None),
                notes=str(row.get('Ghi Chu', '')).strip() if not pd.isna(row.get('Ghi Chu')) else None,
                is_active=True
            )
            db.add(station)
            stations[station_key] = station
            
    # Flush to get station IDs
    print(f"Inserting {len(stations)} PopStations...")
    db.flush()
    
    for idx, row in df.iterrows():
        ma_pd = str(row.get('Mã PD', '')).strip()
        ten_pop = str(row.get('Tên POP', '')).strip() if not pd.isna(row.get('Tên POP')) else ''
        raw_pop_type = str(row.get('Loại POP', '')).strip() if not pd.isna(row.get('Loại POP')) else ''
        station_key = f"{ma_pd}_{ten_pop}_{raw_pop_type}"
        if not ma_pd or ma_pd.lower() == 'nan' or station_key not in stations:
            continue
            
        station_id = stations[station_key].id
        
        # --- 2. MeterPoint ---
        ma_kh = str(row.get('Mã KH', '')).strip() if not pd.isna(row.get('Mã KH')) else None
        ma_diem_do = str(row.get('Mã điểm đo đếm', '')).strip()
        if not ma_diem_do or pd.isna(row.get('Mã điểm đo đếm')) or ma_diem_do.lower() == 'nan':
            # EVN often puts multiple distinct meters under the same Ma KH but omits Ma diem do dem.
            # To prevent data loss (merging different meters), we append the row index to ensure uniqueness.
            ma_diem_do_key = f"{(ma_kh if ma_kh and ma_kh.lower() != 'nan' else ma_pd)}_row{idx}"
        else:
            ma_diem_do_key = ma_diem_do
            
        dia_chi = str(row.get('Địa chỉ', '')).strip() if not pd.isna(row.get('Địa chỉ')) else None
        
        # Ensure unique meter points per station
        meter_key = f"{station_id}_{ten_pop}_{ma_diem_do_key}_{ma_kh}"
        if meter_key not in meter_points:
            mp = MeterPoint(
                station_id=station_id,
                ma_kh=ma_kh if ma_kh and ma_kh.lower() != 'nan' else None,
                ma_diem_do=ma_diem_do if ma_diem_do and ma_diem_do.lower() != 'nan' else None,
                dia_chi=dia_chi if dia_chi and dia_chi.lower() != 'nan' else None,
                is_active=True
            )
            db.add(mp)
            meter_points[meter_key] = mp

    # Flush to get meter point IDs
    print(f"Inserting {len(meter_points)} MeterPoints...")
    db.flush()
    
    # --- 3. Electricity Readings ---
    print("Preparing electricity readings...")
    
    # readings_dict: meter_key -> { month_col: {"tong_cong": {"kwh": 0, "cost": 0}, "components": {"kwh": 0, "cost": 0}} }
    readings_dict = {}
    
    for idx, row in df.iterrows():
        ma_pd = str(row.get('Mã PD', '')).strip()
        ten_pop = str(row.get('Tên POP', '')).strip() if not pd.isna(row.get('Tên POP')) else ''
        raw_pop_type = str(row.get('Loại POP', '')).strip() if not pd.isna(row.get('Loại POP')) else ''
        station_key = f"{ma_pd}_{ten_pop}_{raw_pop_type}"
        if station_key not in stations:
            continue
            
        station_id = stations[station_key].id
        ma_kh = str(row.get('Mã KH', '')).strip() if not pd.isna(row.get('Mã KH')) else None
        ma_diem_do = str(row.get('Mã điểm đo đếm', '')).strip()
        if not ma_diem_do or pd.isna(row.get('Mã điểm đo đếm')) or ma_diem_do.lower() == 'nan':
            ma_diem_do_key = f"{(ma_kh if ma_kh and ma_kh.lower() != 'nan' else ma_pd)}_row{idx}"
        else:
            ma_diem_do_key = ma_diem_do
            
        meter_key = f"{station_id}_{ten_pop}_{ma_diem_do_key}_{ma_kh}"
        mp = meter_points.get(meter_key)
        if not mp:
            continue
            
        phan_loai = str(row.get('Phân loại', '')).strip()
        is_tong_cong = (phan_loai == 'Tổng cộng')
            
        if meter_key not in readings_dict:
            readings_dict[meter_key] = {}
            
        for m_info in months:
            month_col = m_info["kwh_col"]
            cost_col = m_info["cost_col"]
            
            if month_col not in readings_dict[meter_key]:
                readings_dict[meter_key][month_col] = {
                    "tong_cong": {"kwh": Decimal('0'), "cost": Decimal('0')},
                    "components": {"kwh": Decimal('0'), "cost": Decimal('0')},
                    "date_obj": m_info["date_obj"]
                }
                
            kwh = parse_decimal(row.get(month_col))
            cost = parse_decimal(row.get(cost_col))
            
            target = readings_dict[meter_key][month_col]["tong_cong"] if is_tong_cong else readings_dict[meter_key][month_col]["components"]
            
            if kwh is not None:
                target["kwh"] += kwh
            if cost is not None:
                target["cost"] += cost

    print(f"Aggregated {len(readings_dict)} unique reading records.")
    
    # Convert back to objects and bulk insert
    readings_to_insert = []
    batch_size = 5000
    for meter_key, months_data in readings_dict.items():
        mp = meter_points[meter_key]
        for month_col, data in months_data.items():
            tong_cong = data["tong_cong"]
            components = data["components"]
            
            # Use tong_cong if it has kwh > 0, else use components
            if tong_cong["kwh"] > 0 or tong_cong["cost"] > 0:
                final_kwh = tong_cong["kwh"]
                final_cost = tong_cong["cost"]
            else:
                final_kwh = components["kwh"]
                final_cost = components["cost"]
                
            # Only create reading if there is data
            if final_kwh > 0 or final_cost > 0:
                readings_to_insert.append(ElectricityReading(
                    meter_point_id=mp.id,
                    reading_month=data["date_obj"],
                    kwh_consumed=final_kwh,
                    electricity_cost=final_cost,
                    data_source="excel_import",
                    import_batch_id="init_phase3"
                ))
        
        if len(readings_to_insert) >= batch_size:
            db.add_all(readings_to_insert)
            db.flush()
            readings_to_insert = []
            
    if readings_to_insert:
        db.add_all(readings_to_insert)
        db.flush()

    db.commit()
    print("✅ Excel data imported successfully!")
    db.close()

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("file", help="Path to the Excel file")
    args = parser.parse_args()
    
    import_excel_data(args.file)
