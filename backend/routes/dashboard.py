from fastapi import APIRouter, HTTPException

from backend.schemas import LoadDashboardResponse, SaveDashboardRequest
from backend.utils import DASHBOARD_DIR, load_dashboard, save_dashboard

router = APIRouter()


@router.get("/dashboard/list")
def list_dashboards() -> list[str]:
    if not DASHBOARD_DIR.exists():
        return []
    return sorted(
        f.stem for f in DASHBOARD_DIR.glob("*.json")
    )


@router.post("/dashboard/save")
def save_dashboard_api(request: SaveDashboardRequest) -> dict[str, str]:
    try:
        save_dashboard(request.dashboard_name, request.charts)
        return {"message": f"Dashboard '{request.dashboard_name}' saved successfully."}
    except Exception as error:
        raise HTTPException(status_code=400, detail=str(error))


@router.get("/dashboard/load/{dashboard_name}", response_model=LoadDashboardResponse)
def load_dashboard_api(dashboard_name: str) -> LoadDashboardResponse:
    try:
        data = load_dashboard(dashboard_name)
        return LoadDashboardResponse(**data)
    except FileNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error))
    except Exception as error:
        raise HTTPException(status_code=400, detail=str(error))
