from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.routes.upload import router as upload_router
from backend.routes.chart import router as chart_router
from backend.routes.dashboard import router as dashboard_router

app = FastAPI(title="Simple BI Tool API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


app.include_router(upload_router)
app.include_router(chart_router)
app.include_router(dashboard_router)
