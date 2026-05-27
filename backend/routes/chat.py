from fastapi import APIRouter
from backend.models import ChatRequest, ChatResponse
from backend.services.ai_service import chat_with_ai
from backend.services.data_service import get_station, get_reports

router = APIRouter(prefix="/api", tags=["chat"])


@router.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    station_name = None
    recent_reports = None

    if req.station_id:
        station = get_station(req.station_id)
        if station:
            station_name = station["name"]
            reports = get_reports(station_id=req.station_id)
            recent_reports = [r["content"] for r in reports[:3]]

    answer = chat_with_ai(req.question, station_name, recent_reports)
    return ChatResponse(answer=answer)
