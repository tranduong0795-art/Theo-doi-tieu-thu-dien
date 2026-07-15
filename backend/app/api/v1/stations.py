from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import select, distinct
from app.db.session import get_db
from app.models.pop_station import PopStation
from pydantic import BaseModel

router = APIRouter(prefix="/stations", tags=["stations"])


class StationOut(BaseModel):
    id: int
    ma_pd: str
    ten_pop: str | None
    khu_vuc: str | None
    province: str | None
    pop_type: str | None
    notes: str | None
    is_active: bool

    model_config = {"from_attributes": True}


@router.get("/", response_model=list[StationOut])
def list_stations(
    khu_vuc: str | None = Query(None, description="Filter by Khu Vuc code"),
    pop_type: str | None = Query(None, description="Filter by POP type"),
    province: str | None = Query(None, description="Filter by province name"),
    is_active: bool = Query(True),
    db: Session = Depends(get_db),
) -> list[StationOut]:
    """List POP stations with optional filters."""
    stmt = select(PopStation).where(PopStation.is_active == is_active)
    if khu_vuc:
        stmt = stmt.where(PopStation.khu_vuc == khu_vuc)
    if pop_type:
        stmt = stmt.where(PopStation.pop_type == pop_type)
    if province:
        stmt = stmt.where(PopStation.province == province)
    return list(db.execute(stmt).scalars().all())


@router.get("/khu-vuc", response_model=list[str])
def list_khu_vuc(db: Session = Depends(get_db)) -> list[str]:
    """Return all distinct Khu Vuc codes present in the database."""
    stmt = select(distinct(PopStation.khu_vuc)).where(
        PopStation.khu_vuc.is_not(None),
        PopStation.is_active == True,  # noqa: E712
    ).order_by(PopStation.khu_vuc)
    return [row for row in db.execute(stmt).scalars().all()]


@router.get("/provinces", response_model=list[str])
def list_provinces(db: Session = Depends(get_db)) -> list[str]:
    """Return all distinct province names present in the database."""
    stmt = select(distinct(PopStation.province)).where(
        PopStation.province.is_not(None),
        PopStation.is_active == True,  # noqa: E712
    ).order_by(PopStation.province)
    return [row for row in db.execute(stmt).scalars().all()]


@router.get("/pop-types", response_model=list[str])
def list_pop_types(db: Session = Depends(get_db)) -> list[str]:
    """Return all distinct POP types (normalized) in the database."""
    stmt = select(distinct(PopStation.pop_type)).where(
        PopStation.pop_type.is_not(None),
        PopStation.is_active == True,  # noqa: E712
    ).order_by(PopStation.pop_type)
    return [row for row in db.execute(stmt).scalars().all()]
