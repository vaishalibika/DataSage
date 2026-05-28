from fastapi import APIRouter, HTTPException

from backend.schemas import ChartRequest, ChartResponse
from backend.store import DATASETS
from backend.utils import build_chart_payload

router = APIRouter()


@router.post("/chart", response_model=ChartResponse)
def generate_chart(request: ChartRequest) -> ChartResponse:
    item = DATASETS.get(request.dataset_id)

    if not item:
        raise HTTPException(status_code=404, detail="Dataset not found.")

    try:
        payload = build_chart_payload(request, item["df"], item["schema"])
        return ChartResponse(**payload)
    except Exception as error:
        raise HTTPException(status_code=400, detail=str(error))
