from uuid import uuid4

from fastapi import APIRouter, File, HTTPException, UploadFile

from backend.schemas import UploadResponse
from backend.store import DATASETS, UPLOAD_HISTORY
from backend.utils import detect_schema, make_json_safe, prepare_dataframe, read_file

router = APIRouter()


@router.get("/history")
def get_upload_history() -> list[dict]:
    return list(UPLOAD_HISTORY)


@router.get("/dataset/{dataset_id}")
def get_dataset_info(dataset_id: str) -> UploadResponse:
    item = DATASETS.get(dataset_id)
    if not item:
        raise HTTPException(status_code=404, detail="Dataset not found.")
    df = item["df"]
    preview_df = make_json_safe(df.head(10))
    return UploadResponse(
        dataset_id=dataset_id,
        filename=item["filename"],
        rows=len(df),
        columns=list(df.columns),
        schema=item["schema"],
        preview=preview_df.to_dict(orient="records"),
    )


@router.post("/upload", response_model=UploadResponse)
async def upload_dataset(file: UploadFile = File(...)) -> UploadResponse:
    if not file.filename:
        raise HTTPException(status_code=400, detail="Filename is missing.")

    try:
        content = await file.read()
        df = read_file(file.filename, content)
        df = prepare_dataframe(df)
        schema = detect_schema(df)

        dataset_id = str(uuid4())
        DATASETS[dataset_id] = {
            "df": df,
            "schema": schema,
            "filename": file.filename,
        }

        UPLOAD_HISTORY.appendleft({
            "dataset_id": dataset_id,
            "filename": file.filename,
            "rows": len(df),
            "columns": list(df.columns),
        })

        preview_df = make_json_safe(df.head(10))

        return UploadResponse(
            dataset_id=dataset_id,
            filename=file.filename,
            rows=len(df),
            columns=list(df.columns),
            schema=schema,
            preview=preview_df.to_dict(orient="records"),
        )
    except Exception as error:
        raise HTTPException(status_code=400, detail=str(error))
