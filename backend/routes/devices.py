from fastapi import APIRouter
from backend.services.data_service import get_devices_by_station, get_device_status_summary, get_power_trend

router = APIRouter(prefix="/api/stations", tags=["devices"])


@router.get("/{station_id}/devices")
def list_devices(station_id: int):
    return get_devices_by_station(station_id)


@router.get("/{station_id}/devices/status")
def device_status(station_id: int):
    return get_device_status_summary(station_id)


@router.get("/{station_id}/power-trend")
def power_trend(station_id: int, days: int = 30):
    return get_power_trend(station_id, days)
