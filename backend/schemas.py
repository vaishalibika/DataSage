from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class UploadResponse(BaseModel):
    dataset_id: str
    filename: str
    rows: int
    columns: List[str]
    schema: Dict[str, str]
    preview: List[Dict[str, Any]]


class ChartRequest(BaseModel):
    dataset_id: str
    chart_type: str
    x: str
    y: List[str]
    color: Optional[str] = None
    aggregation: str = "sum"
    sort_by: str = "x"
    sort_type: str = "asc"


class ChartResponse(BaseModel):
    chart_type: str
    x: str
    y: List[str]
    color: Optional[str] = None
    aggregation: str
    sort_by: str
    sort_type: str
    title: str
    data_mode: str
    data: List[Dict[str, Any]]
    x_order: List[Any] = Field(default_factory=list)
    insight: str = ""


class SaveDashboardRequest(BaseModel):
    dashboard_name: str
    charts: List[Dict[str, Any]]


class LoadDashboardResponse(BaseModel):
    dashboard_name: str
    charts: List[Dict[str, Any]]
