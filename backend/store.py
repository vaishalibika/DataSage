from collections import deque

DATASETS = {}

# Last 10 uploads: deque of {"dataset_id": str, "filename": str, "rows": int, "columns": [...]}
UPLOAD_HISTORY = deque(maxlen=10)
