from fastapi import APIRouter, Depends, Query, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from sqlalchemy import select, func, and_, distinct
from datetime import date
from pydantic import BaseModel
from decimal import Decimal
from app.db.session import get_db
from app.models.pop_station import PopStation
from app.models.meter_point import MeterPoint
from app.models.electricity_reading import ElectricityReading
from app.services.period_comparison import get_comparison_periods, format_period_label, DateRange

router = APIRouter(prefix="/electricity", tags=["electricity"])


class MonthlyTrend(BaseModel):
    month: str          # e.g. "01/2025"
    reading_month: date
    total_kwh: Decimal | None
    total_cost: int | None
    station_count: int


class ComparisonResult(BaseModel):
    current_period: str
    comparison_period: str
    offset_months: int
    current_kwh: Decimal | None
    comparison_kwh: Decimal | None
    kwh_delta: Decimal | None
    kwh_delta_pct: float | None
    current_cost: int | None
    comparison_cost: int | None
    cost_delta: int | None
    cost_delta_pct: float | None
    current_station_count: int
    comparison_station_count: int


class DetailedComparisonItem(BaseModel):
    station_id: int
    ma_pd: str
    ten_pop: str | None
    pop_type: str | None
    current_kwh: Decimal | None
    comparison_kwh: Decimal | None
    delta: Decimal | None
    delta_pct: float | None

class SummaryResult(BaseModel):
    total_kwh: Decimal | None
    total_cost: int | None
    station_count: int
    meter_count: int
    date_from: date | None
    date_to: date | None


def _build_filter(
    db: Session,
    khu_vuc: str | None,
    pop_type: str | None,
    province: str | None,
) -> list:
    """Build SQLAlchemy filter conditions for electricity queries."""
    conditions = []
    if khu_vuc:
        conditions.append(PopStation.khu_vuc == khu_vuc)
    if pop_type:
        conditions.append(PopStation.pop_type == pop_type)
    if province:
        conditions.append(PopStation.province == province)
    return conditions


@router.get("/trend", response_model=list[MonthlyTrend])
def get_trend(
    date_from: date | None = Query(None),
    date_to: date | None = Query(None),
    khu_vuc: str | None = Query(None),
    pop_type: str | None = Query(None),
    province: str | None = Query(None),
    db: Session = Depends(get_db),
) -> list[MonthlyTrend]:
    """
    Monthly electricity trend.
    Returns total KWh + cost per month, filtered by region/pop_type/province.
    """
    station_conditions = _build_filter(db, khu_vuc, pop_type, province)

    stmt = (
        select(
            ElectricityReading.reading_month,
            func.sum(ElectricityReading.kwh_consumed).label("total_kwh"),
            func.sum(ElectricityReading.electricity_cost).label("total_cost"),
            func.count(distinct(MeterPoint.station_id)).label("station_count"),
        )
        .join(MeterPoint, ElectricityReading.meter_point_id == MeterPoint.id)
        .join(PopStation, MeterPoint.station_id == PopStation.id)
        .where(PopStation.is_active == True)  # noqa: E712
    )

    if station_conditions:
        stmt = stmt.where(and_(*station_conditions))
    if date_from:
        stmt = stmt.where(ElectricityReading.reading_month >= date_from)
    if date_to:
        stmt = stmt.where(ElectricityReading.reading_month <= date_to)

    stmt = stmt.group_by(ElectricityReading.reading_month).order_by(ElectricityReading.reading_month)

    rows = db.execute(stmt).all()
    return [
        MonthlyTrend(
            month=r.reading_month.strftime("%m/%Y"),
            reading_month=r.reading_month,
            total_kwh=r.total_kwh,
            total_cost=int(r.total_cost) if r.total_cost else None,
            station_count=r.station_count,
        )
        for r in rows
    ]


@router.get("/comparison", response_model=ComparisonResult)
def get_comparison(
    reference_month: date = Query(..., description="Reference month (any day in that month)"),
    offset_months: int = Query(1, ge=1, le=36, description="Months back for comparison"),
    khu_vuc: str | None = Query(None),
    pop_type: str | None = Query(None),
    province: str | None = Query(None),
    db: Session = Depends(get_db),
) -> ComparisonResult:
    """
    Compare current period vs offset period.
    offset_months=1 -> vs previous month
    offset_months=12 -> vs same month last year
    """
    current_range, comparison_range = get_comparison_periods(reference_month, offset_months)
    station_conditions = _build_filter(db, khu_vuc, pop_type, province)

    def _query_period(period: DateRange) -> dict:
        stmt = (
            select(
                func.sum(ElectricityReading.kwh_consumed).label("total_kwh"),
                func.sum(ElectricityReading.electricity_cost).label("total_cost"),
                func.count(distinct(MeterPoint.station_id)).label("station_count"),
            )
            .join(MeterPoint, ElectricityReading.meter_point_id == MeterPoint.id)
            .join(PopStation, MeterPoint.station_id == PopStation.id)
            .where(
                ElectricityReading.reading_month >= period.start,
                ElectricityReading.reading_month <= period.end,
                PopStation.is_active == True,  # noqa: E712
            )
        )
        if station_conditions:
            stmt = stmt.where(and_(*station_conditions))
        row = db.execute(stmt).one()
        return {
            "kwh": row.total_kwh,
            "cost": int(row.total_cost) if row.total_cost else None,
            "stations": row.station_count or 0,
        }

    curr = _query_period(current_range)
    comp = _query_period(comparison_range)

    # Compute deltas — None if either period has no data
    kwh_delta = None
    kwh_delta_pct = None
    if curr["kwh"] is not None and comp["kwh"] is not None:
        kwh_delta = curr["kwh"] - comp["kwh"]
        if comp["kwh"] != 0:
            kwh_delta_pct = float(kwh_delta / comp["kwh"] * 100)

    cost_delta = None
    cost_delta_pct = None
    if curr["cost"] is not None and comp["cost"] is not None:
        cost_delta = curr["cost"] - comp["cost"]
        if comp["cost"] != 0:
            cost_delta_pct = float(cost_delta / comp["cost"] * 100)

    return ComparisonResult(
        current_period=format_period_label(current_range),
        comparison_period=format_period_label(comparison_range),
        offset_months=offset_months,
        current_kwh=curr["kwh"],
        comparison_kwh=comp["kwh"],
        kwh_delta=kwh_delta,
        kwh_delta_pct=kwh_delta_pct,
        current_cost=curr["cost"],
        comparison_cost=comp["cost"],
        cost_delta=cost_delta,
        cost_delta_pct=cost_delta_pct,
        current_station_count=curr["stations"],
        comparison_station_count=comp["stations"],
    )


@router.get("/comparison/detailed", response_model=list[DetailedComparisonItem])
def get_comparison_detailed(
    reference_month: date = Query(..., description="Reference month (any day in that month)"),
    offset_months: int = Query(1, ge=1, le=36, description="Months back for comparison"),
    khu_vuc: str | None = Query(None),
    pop_type: str | None = Query(None),
    province: str | None = Query(None),
    db: Session = Depends(get_db),
) -> list[DetailedComparisonItem]:
    """
    Compare current vs offset period for each individual PopStation.
    """
    current_range, comparison_range = get_comparison_periods(reference_month, offset_months)
    station_conditions = _build_filter(db, khu_vuc, pop_type, province)

    def _query_period_detailed(period: DateRange) -> dict:
        stmt = (
            select(
                PopStation.id,
                PopStation.ma_pd,
                PopStation.ten_pop,
                PopStation.pop_type,
                func.sum(ElectricityReading.kwh_consumed).label("total_kwh")
            )
            .join(MeterPoint, ElectricityReading.meter_point_id == MeterPoint.id)
            .join(PopStation, MeterPoint.station_id == PopStation.id)
            .where(
                ElectricityReading.reading_month >= period.start,
                ElectricityReading.reading_month <= period.end,
                PopStation.is_active == True,  # noqa: E712
            )
        )
        if station_conditions:
            stmt = stmt.where(and_(*station_conditions))
        
        stmt = stmt.group_by(PopStation.id, PopStation.ma_pd, PopStation.ten_pop, PopStation.pop_type)
        rows = db.execute(stmt).all()
        return {row.id: row for row in rows}

    curr_dict = _query_period_detailed(current_range)
    comp_dict = _query_period_detailed(comparison_range)

    # Merge all station IDs that appear in either period
    all_station_ids = set(curr_dict.keys()) | set(comp_dict.keys())
    
    results = []
    for sid in all_station_ids:
        curr_row = curr_dict.get(sid)
        comp_row = comp_dict.get(sid)
        
        # Use whichever row has the metadata
        meta = curr_row if curr_row else comp_row
        
        curr_kwh = curr_row.total_kwh if curr_row else None
        comp_kwh = comp_row.total_kwh if comp_row else None
        
        delta = None
        delta_pct = None
        if curr_kwh is not None and comp_kwh is not None:
            delta = curr_kwh - comp_kwh
            if comp_kwh != 0:
                delta_pct = float(delta / comp_kwh * 100)
                
        results.append(DetailedComparisonItem(
            station_id=meta.id,
            ma_pd=meta.ma_pd,
            ten_pop=meta.ten_pop,
            pop_type=meta.pop_type,
            current_kwh=curr_kwh,
            comparison_kwh=comp_kwh,
            delta=delta,
            delta_pct=delta_pct
        ))

    # Sort by delta_pct descending by default
    results.sort(key=lambda x: x.delta_pct if x.delta_pct is not None else -999999, reverse=True)
    return results


@router.get("/summary", response_model=SummaryResult)
def get_summary(
    date_from: date | None = Query(None),
    date_to: date | None = Query(None),
    khu_vuc: str | None = Query(None),
    pop_type: str | None = Query(None),
    province: str | None = Query(None),
    db: Session = Depends(get_db),
) -> SummaryResult:
    """Overall KPI summary: total KWh, cost, station count, meter count."""
    station_conditions = _build_filter(db, khu_vuc, pop_type, province)

    stmt = (
        select(
            func.sum(ElectricityReading.kwh_consumed).label("total_kwh"),
            func.sum(ElectricityReading.electricity_cost).label("total_cost"),
            func.count(distinct(MeterPoint.station_id)).label("station_count"),
            func.count(distinct(ElectricityReading.meter_point_id)).label("meter_count"),
            func.min(ElectricityReading.reading_month).label("date_from"),
            func.max(ElectricityReading.reading_month).label("date_to"),
        )
        .join(MeterPoint, ElectricityReading.meter_point_id == MeterPoint.id)
        .join(PopStation, MeterPoint.station_id == PopStation.id)
        .where(PopStation.is_active == True)  # noqa: E712
    )
    if station_conditions:
        stmt = stmt.where(and_(*station_conditions))
    if date_from:
        stmt = stmt.where(ElectricityReading.reading_month >= date_from)
    if date_to:
        stmt = stmt.where(ElectricityReading.reading_month <= date_to)

    row = db.execute(stmt).one()
    return SummaryResult(
        total_kwh=row.total_kwh,
        total_cost=int(row.total_cost) if row.total_cost else None,
        station_count=row.station_count or 0,
        meter_count=row.meter_count or 0,
        date_from=row.date_from,
        date_to=row.date_to,
    )


@router.post("/weather-sync")
def trigger_weather_sync(background_tasks: BackgroundTasks, is_historical: bool = Query(False)):
    """
    Trigger the Obscura scraper to sync weather data in the background.
    """
    def run_sync_script(historical: bool):
        import subprocess
        import os
        base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
        script_path = os.path.join(base_dir, "scripts", "weather_sync.py")
        
        cmd = ["python", script_path]
        if historical:
            cmd.append("--scrape-history")
        else:
            cmd.append("--sync")
            
        print(f"[WeatherSync] Starting background sync: {' '.join(cmd)}")
        try:
            subprocess.run(cmd, cwd=base_dir, check=True)
            print("[WeatherSync] Finished successfully.")
        except subprocess.CalledProcessError as e:
            print(f"[WeatherSync] Error running sync: {e}")

    background_tasks.add_task(run_sync_script, is_historical)
    return {"status": "accepted", "message": "Weather sync started in background"}


@router.get("/weather-sync-status")
def get_weather_sync_status():
    """
    Get the background sync status from the temp file.
    """
    import os
    import json
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
    status_file = os.path.join(base_dir, "tmp", "sync_status.json")
    
    if not os.path.exists(status_file):
        return {"status": "Chưa có tiến trình nào", "percent": 0}
        
    try:
        with open(status_file, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data
    except Exception:
        return {"status": "Đang đọc trạng thái...", "percent": 0}


@router.get("/correlation")
def get_correlation_data(
    khu_vuc: str | None = Query(None),
    pop_type: str | None = Query(None),
    province: str | None = Query(None),
    db: Session = Depends(get_db)
):
    """
    Get correlation data between electricity consumption and temperature per month.
    """
    station_conditions = _build_filter(db, khu_vuc, pop_type, province)
    
    # 1. Get Monthly Electricity
    elec_stmt = (
        select(
            func.date_trunc('month', ElectricityReading.reading_month).label("month"),
            func.sum(ElectricityReading.kwh_consumed).label("total_kwh")
        )
        .join(MeterPoint, ElectricityReading.meter_point_id == MeterPoint.id)
        .join(PopStation, MeterPoint.station_id == PopStation.id)
        .where(PopStation.is_active == True)  # noqa: E712
    )
    if station_conditions:
        elec_stmt = elec_stmt.where(and_(*station_conditions))
        
    elec_stmt = elec_stmt.group_by("month").order_by("month")
    elec_rows = db.execute(elec_stmt).all()
    
    # 2. Get Monthly Weather
    # Weather is per province per day. We want monthly average across all requested provinces.
    from app.models.weather_record import WeatherRecord
    weather_stmt = (
        select(
            func.date_trunc('month', WeatherRecord.date).label("month"),
            func.avg(WeatherRecord.avg_temperature).label("avg_temp")
        )
    )
    # If province is filtered, apply it
    if province:
        weather_stmt = weather_stmt.where(WeatherRecord.province == province)
    elif khu_vuc:
        # If khu_vuc is filtered, we need to map khu_vuc to province
        from app.services.khu_vuc_mapping import resolve_province
        prov = resolve_province(khu_vuc)
        if prov:
            weather_stmt = weather_stmt.where(WeatherRecord.province == prov)
            
    weather_stmt = weather_stmt.group_by("month").order_by("month")
    weather_rows = db.execute(weather_stmt).all()
    
    # Merge
    weather_dict = {row.month.strftime("%m/%Y") if row.month else "": row.avg_temp for row in weather_rows}
    
    results = []
    for row in elec_rows:
        if not row.month:
            continue
        month_label = row.month.strftime("%m/%Y")
        results.append({
            "month": month_label,
            "kwh": row.total_kwh,
            "temp": round(weather_dict.get(month_label, 0), 1) if weather_dict.get(month_label) else None
        })
        
    return results
