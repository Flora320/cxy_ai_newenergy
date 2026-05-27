from fastapi import APIRouter, HTTPException
from backend.services.data_service import get_stations, get_station

router = APIRouter(prefix="/api/stations", tags=["stations"])


@router.get("")
def list_stations():
    return get_stations()


@router.get("/{station_id}")
def get_station_detail(station_id: int):
    station = get_station(station_id)
    if not station:
        raise HTTPException(status_code=404, detail="电站不存在")
    return station
