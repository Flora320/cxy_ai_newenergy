from pydantic import BaseModel
from typing import Optional
from datetime import date


class StationOut(BaseModel):
    id: int
    name: str
    address: Optional[str] = None
    capacity_kW: Optional[float] = None
    created_at: Optional[str] = None


class DeviceOut(BaseModel):
    id: int
    station_id: int
    name: str
    type: str
    capacity: Optional[str] = None
    status: str
    updated_at: Optional[str] = None


class DeviceStatusSummary(BaseModel):
    total_devices: int
    normal_devices: int
    fault_devices: int
    maintenance_devices: int
    devices: list[DeviceOut]


class PowerTrendItem(BaseModel):
    date: str
    power_kWh: float


class ReportGenerateRequest(BaseModel):
    station_id: int
    report_type: str  # 日报/周报/月报
    start_date: str
    end_date: str


class ReportGenerateResponse(BaseModel):
    report_id: int
    status: str


class ReportOut(BaseModel):
    id: int
    station_id: int
    report_type: str
    start_date: str
    end_date: str
    content: str
    created_at: Optional[str] = None


class ChatRequest(BaseModel):
    station_id: Optional[int] = None
    question: str


class ChatResponse(BaseModel):
    answer: str
