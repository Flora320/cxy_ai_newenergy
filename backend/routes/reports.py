import traceback
from fastapi import APIRouter, HTTPException
from backend.models import ReportGenerateRequest, ReportGenerateResponse
from backend.services.data_service import (
    get_station, get_devices_by_station, get_power_trend,
    save_report, get_report, get_reports,
)
from backend.services.ai_service import generate_report

router = APIRouter(prefix="/api/reports", tags=["reports"])


@router.post("/generate")
def generate(req: ReportGenerateRequest):
    station = get_station(req.station_id)
    if not station:
        raise HTTPException(status_code=404, detail="电站不存在")

    devices = get_devices_by_station(req.station_id)
    power_data = get_power_trend(req.station_id, days=365)

    # Filter power data by date range
    filtered_power = [
        p for p in power_data
        if req.start_date <= p["date"] <= req.end_date
    ]

    try:
        content = generate_report(
            station["name"], req.report_type,
            req.start_date, req.end_date,
            devices, filtered_power,
        )
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"AI 生成报告失败: {str(e)}")

    report_id = save_report(
        station_id=req.station_id,
        report_type=req.report_type,
        start_date=req.start_date,
        end_date=req.end_date,
        content=content,
    )

    return {"report_id": report_id, "status": "completed", "content": content}


@router.get("/{report_id}")
def get_report_detail(report_id: int):
    report = get_report(report_id)
    if not report:
        raise HTTPException(status_code=404, detail="报告不存在")
    return report


@router.get("")
def list_reports(station_id: int | None = None, report_type: str | None = None):
    return get_reports(station_id, report_type)
