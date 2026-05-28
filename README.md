# DataSage — A Simple BI Tool

DataSage is a lightweight, self-service Business Intelligence tool that lets you upload datasets (CSV / Excel), build interactive charts, and assemble dashboards — all from your browser.

## Architecture

| Layer | Technology | Entry Point |
|-------|-----------|-------------|
| **Backend** | FastAPI | `backend/app.py` |
| **Frontend** | Streamlit | `frontend/app.py` |

The backend exposes a REST API for file upload, chart generation, and dashboard persistence. The Streamlit frontend consumes these endpoints and renders interactive Plotly visualisations.

## Project Structure

```
├── backend/
│   ├── __init__.py
│   ├── app.py              # FastAPI application, middleware, router registration
│   ├── schemas.py           # Pydantic request / response models
│   ├── store.py             # In-memory dataset store
│   ├── utils.py             # Data processing, aggregation, chart payload builders
│   └── routes/
│       ├── __init__.py
│       ├── upload.py        # POST /upload — file ingestion
│       ├── chart.py         # POST /chart — chart data generation
│       └── dashboard.py     # POST /dashboard/save, GET /dashboard/load/{name}
├── frontend/
│   └── app.py               # Streamlit UI
├── saved_dashboards/         # Auto-created directory for persisted dashboards (JSON)
├── requirements.txt
├── .gitignore
└── README.md
```

## Features

- **Upload** CSV or Excel files which are parsed, cleaned, and schema-detected automatically.
- **Chart Types** — Bar, Grouped Bar, Stacked Bar, Line, Area, Pie, Scatter, and Table.
- **Visual Settings** — Choose X / Y axes, color dimension, aggregation (sum, mean, count), and sort order.
- **Auto Insight** — Each chart generates a one-line insight (e.g., highest value category).
- **Dashboard Builder** — Add multiple charts to a dashboard, displayed in a 2-column grid.
- **Dashboard Persistence** — Save and load dashboards as JSON files.

## Packages & Dependencies

### Direct (core) packages

| Package | Version | Role |
|---------|---------|------|
| **fastapi** | 0.136.0 | Async REST API framework that powers the backend |
| **uvicorn** | 0.44.0 | Lightning-fast ASGI server used to run the FastAPI app |
| **starlette** | 1.0.0 | ASGI toolkit underlying FastAPI (routing, middleware, CORS) |
| **pydantic** | 2.13.2 | Data validation & serialisation for request/response models |
| **python-multipart** | 0.0.26 | Parses `multipart/form-data` file uploads in FastAPI |
| **pandas** | 3.0.2 | DataFrame-based data manipulation, aggregation, and cleaning |
| **numpy** | 2.4.4 | Numerical computing library used by Pandas internally |
| **openpyxl** | 3.1.5 | Read/write Excel `.xlsx` files (Pandas Excel engine) |
| **plotly** | 6.7.0 | Interactive charting library rendered in the Streamlit frontend |
| **streamlit** | 1.56.0 | Rapid data-app framework for the frontend UI |
| **requests** | 2.33.1 | HTTP client used by the frontend to call the backend API |

### Transitive (auto-installed) packages

These are pulled in automatically by the packages above — no direct code imports needed:

| Package | Pulled in by |
|---------|-------------|
| altair | streamlit |
| annotated-doc, annotated-types | fastapi / pydantic |
| anyio | starlette |
| attrs, jsonschema, jsonschema-specifications, referencing, rpds-py | altair → jsonschema |
| blinker | streamlit |
| cachetools | streamlit |
| certifi, charset-normalizer, idna, urllib3 | requests |
| click | uvicorn |
| et_xmlfile | openpyxl |
| gitdb, GitPython, smmap | streamlit |
| h11 | uvicorn |
| Jinja2, MarkupSafe | altair / starlette |
| narwhals | plotly |
| packaging | plotly / streamlit |
| pillow | streamlit |
| protobuf | streamlit |
| pyarrow | streamlit |
| pydantic_core | pydantic |
| pydeck | streamlit |
| python-dateutil, six | pandas |
| tenacity | streamlit |
| toml | streamlit |
| tornado | streamlit |
| typing-extensions, typing-inspection | pydantic / fastapi |

## Prerequisites

- **Python 3.10+** — Download from [python.org](https://www.python.org/downloads/)
- **pip** — Comes bundled with Python 3.10+
- **Git** — Optional, to clone the repository (download from [git-scm.com](https://git-scm.com/))
- **Virtual Environment Support** — Built into Python; no additional installation needed

## Installation & Setup

### Option 1: Using Virtual Environment (Recommended)

#### **Windows**

1. **Clone or download the repository**
   ```powershell
   # Using Git (if installed)
   git clone <repo-url>
   cd DataSage
   
   # Or download the ZIP and extract it
   ```

2. **Create a virtual environment**
   ```powershell
   python -m venv venv
   ```

3. **Activate the virtual environment**
   ```powershell
   .\venv\Scripts\activate
   ```
   
   You should see `(venv)` appear in your terminal prompt.

4. **Install dependencies**
   ```powershell
   pip install -r requirements.txt
   ```

5. **Start the backend (Terminal 1)**
   ```powershell
   python -m uvicorn backend.app:app --reload --host 127.0.0.1 --port 8000
   ```
   
   Backend will be available at: **http://127.0.0.1:8000**

6. **Start the frontend (Terminal 2)**
   ```powershell
   # First activate the virtual environment in the new terminal
   .\venv\Scripts\activate
   
   # Then run Streamlit
   streamlit run frontend/app.py
   ```
   
   Frontend will open at: **http://localhost:8501**

---

#### **macOS & Linux**

1. **Clone or download the repository**
   ```bash
   git clone <repo-url>
   cd DataSage
   ```

2. **Create a virtual environment**
   ```bash
   python3 -m venv venv
   ```

3. **Activate the virtual environment**
   ```bash
   source venv/bin/activate
   ```
   
   You should see `(venv)` appear in your terminal prompt.

4. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

5. **Start the backend (Terminal 1)**
   ```bash
   python -m uvicorn backend.app:app --reload --host 127.0.0.1 --port 8000
   ```
   
   Backend will be available at: **http://127.0.0.1:8000**

6. **Start the frontend (Terminal 2)**
   ```bash
   source venv/bin/activate
   streamlit run frontend/app.py
   ```
   
   Frontend will open at: **http://localhost:8501**

---

### Option 2: Using Conda (Alternative)

If you have **Anaconda** or **Miniconda** installed:

#### **Windows, macOS & Linux**

```bash
# Create conda environment
conda create -n datasage python=3.11 -y

# Activate environment
conda activate datasage

# Install dependencies
pip install -r requirements.txt

# Start backend (Terminal 1)
python -m uvicorn backend.app:app --reload --host 127.0.0.1 --port 8000

# Start frontend (Terminal 2)
streamlit run frontend/app.py
```

---

### Verification

After starting both services, verify they're running:

- **Backend Health Check:** Open [http://127.0.0.1:8000/health](http://127.0.0.1:8000/health) — should return `{"status": "ok"}`
- **API Documentation:** Open [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs) — Swagger UI
- **Frontend:** Open [http://localhost:8501](http://localhost:8501) — Streamlit app

> **Note:** Both the backend and frontend must be running simultaneously. The frontend sends HTTP requests to the backend at `http://127.0.0.1:8000`.

## Deactivating the Virtual Environment

When you're done working on the project:

**Windows:**
```powershell
deactivate
```

**macOS & Linux:**
```bash
deactivate
```

Or close the terminal window entirely.

## Troubleshooting

### Issue: `python` or `python3` command not found

**Solution:** 
- Ensure Python is installed and added to your system PATH
- Restart your terminal after installing Python
- On macOS, you may need to use `python3` instead of `python`

### Issue: `pip: command not found`

**Solution:**
- Ensure Python 3.10+ is installed (pip comes bundled)
- Try: `python -m pip install -r requirements.txt` instead of `pip install -r requirements.txt`

### Issue: Virtual environment activation fails

**Windows:**
- Ensure you're in PowerShell or Command Prompt, not Git Bash
- If using PowerShell, you may need to enable script execution: `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser`

**macOS/Linux:**
- Ensure the venv folder exists in your project directory
- Check file permissions: `chmod +x venv/bin/activate`

### Issue: Backend or frontend won't start

**Solution:**
1. Verify the virtual environment is activated (should see `(venv)` in terminal prompt)
2. Verify dependencies are installed: `pip list | grep -E "fastapi|streamlit|uvicorn"`
3. Check if ports 8000 and 8501 are already in use:
   - Windows: `netstat -ano | findstr :8000`
   - macOS/Linux: `lsof -i :8000`
4. If ports are in use, kill the process or specify different ports: `python -m uvicorn backend.app:app --reload --port 8001`

### Issue: CORS errors in the browser console

**Solution:**
- The backend CORS middleware is pre-configured to allow all origins. If errors persist, check that the backend is running and accessible at `http://127.0.0.1:8000`.

### Issue: File upload fails

**Solution:**
- Ensure the backend is running (`http://127.0.0.1:8000/health` returns `{"status": "ok"}`)
- Check that CSV/Excel files are under 50MB
- Verify file format is either `.csv` or `.xlsx`/`.xls`

### Issue: `ModuleNotFoundError` when running the app

**Solution:**
- Verify the virtual environment is activated
- Reinstall dependencies: `pip install -r requirements.txt --force-reinstall`
- Check you're running commands from the project root directory (where `backend/` and `frontend/` folders are)

## Useful Commands

### Dependency Management

| Command | Purpose |
|---------|---------|
| `pip install -r requirements.txt` | Install all dependencies |
| `pip list` | List all installed packages |
| `pip install <package>` | Install a new package |
| `pip uninstall <package>` | Remove a package |
| `pip freeze > requirements.txt` | Update requirements.txt with current environment |

### Development

| Command | Purpose |
|---------|---------|
| `python -m uvicorn backend.app:app --reload` | Start backend with auto-reload |
| `streamlit run frontend/app.py` | Start frontend |
| `deactivate` | Deactivate virtual environment |

### Cleaning Up

| Command | Purpose |
|---------|---------|
| `rm -rf venv` (macOS/Linux) / `rmdir /s venv` (Windows) | Remove virtual environment |
| `pip cache purge` | Clear pip cache |

## Environment Variables (Optional)

You can optionally configure the application using environment variables:

```bash
# Windows (PowerShell)
$env:UVICORN_HOST = "127.0.0.1"
$env:UVICORN_PORT = "8000"

# macOS/Linux (Bash)
export UVICORN_HOST="127.0.0.1"
export UVICORN_PORT="8000"
```

Then run: `python -m uvicorn backend.app:app --reload`

### Endpoint Details

#### `GET /health`
Health check endpoint.

**Request:**
```bash
curl http://127.0.0.1:8000/health
```

**Response:**
```json
{
  "status": "ok"
}
```

---

#### `POST /upload`
Upload and ingest a CSV or Excel file.

**Request:**
```bash
curl -F "file=@data.csv" http://127.0.0.1:8000/upload
```

**Request Body:**
- `file` (multipart/form-data) — CSV or Excel file

**Response:**
```json
{
  "dataset_id": "unique-id-123",
  "filename": "data.csv",
  "rows": 1000,
  "columns": 5,
  "schema": {
    "Name": "string",
    "Age": "integer",
    "Salary": "float"
  },
  "preview": [
    {"Name": "Alice", "Age": 30, "Salary": 50000},
    {"Name": "Bob", "Age": 28, "Salary": 48000}
  ]
}
```

---

#### `POST /chart`
Generate chart data for a dataset.

**Request:**
```json
{
  "dataset_id": "unique-id-123",
  "chart_type": "bar",
  "x_axis": "Category",
  "y_axis": "Sales",
  "color_dimension": "Region",
  "aggregation": "sum",
  "sort_by": "desc"
}
```

**Parameters:**
- `dataset_id` — ID returned from `/upload`
- `chart_type` — `"bar"`, `"grouped_bar"`, `"stacked_bar"`, `"line"`, `"area"`, `"pie"`, `"scatter"`, `"table"`
- `x_axis` — Column name for X-axis (categorical)
- `y_axis` — Column name for Y-axis (numerical)
- `color_dimension` — Optional: column name for color grouping
- `aggregation` — `"sum"`, `"mean"`, `"count"`
- `sort_by` — `"asc"` or `"desc"`

**Response:**
```json
{
  "data": [...],
  "layout": {...},
  "insight": "Sales peaked in Q4 with $500,000, up 25% from Q3."
}
```

---

#### `POST /dashboard/save`
Save a dashboard configuration.

**Request:**
```json
{
  "name": "Q4-Sales-Report",
  "charts": [
    {
      "dataset_id": "id-123",
      "chart_type": "bar",
      "x_axis": "Month",
      "y_axis": "Revenue"
    }
  ]
}
```

**Response:**
```json
{
  "success": true,
  "message": "Dashboard saved successfully",
  "path": "saved_dashboards/Q4-Sales-Report.json"
}
```

---

#### `GET /dashboard/load/{name}`
Load a previously saved dashboard.

**Request:**
```bash
curl http://127.0.0.1:8000/dashboard/load/Q4-Sales-Report
```

**Response:**
```json
{
  "name": "Q4-Sales-Report",
  "charts": [...]
}
```

## Project Statistics

| Metric | Value |
|--------|-------|
| **Total Dependencies** | 48 packages |
| **Core Backend Packages** | 11 |
| **Supported Chart Types** | 8 |
| **Max File Size (Default)** | 50 MB |
| **Data Storage** | In-memory (session-based) |
| **Dashboard Persistence** | JSON files in `saved_dashboards/` |

## Performance Considerations

- **Large Datasets:** For datasets >100MB, consider chunking or filtering before upload
- **Aggregations:** Complex aggregations on 1M+ rows may take 5-10 seconds
- **Concurrent Users:** Designed for single-user/small team use; not recommended for multi-tenant production
- **Memory Usage:** Each uploaded dataset is stored in memory; reload/restart to free memory

## Security Notes

- **CORS:** Configured to allow all origins (`*`). For production, restrict to known domains.
- **File Validation:** Only CSV and Excel files are accepted; other formats are rejected.
- **Input Sanitization:** Pydantic validates all request inputs; SQL injection is not applicable (no database).
- **No Authentication:** DataSage has no built-in user authentication. Deploy behind a proxy (nginx, Apache) for production use.

## Contributing & Customization

### Adding a New Chart Type

1. Update `backend/schemas.py` — Add the new chart type to `ChartType` enum
2. Update `backend/utils.py` — Implement the chart generation logic
3. Update `frontend/app.py` — Add UI controls for the new chart type

### Modifying API Response Format

- Edit `backend/schemas.py` — Update Pydantic models
- Changes automatically reflect in Swagger UI

### Changing Default Ports

**Backend:**
```bash
python -m uvicorn backend.app:app --reload --host 127.0.0.1 --port 9000
```

**Frontend:**
```bash
streamlit run frontend/app.py --server.port 9501
```

Then update the backend URL in `frontend/app.py`:
```python
BACKEND_API_URL = "http://127.0.0.1:9000"  # Change port here
```

## Usage Guide

### Basic Workflow

1. **Open the Frontend**
   - Navigate to [http://localhost:8501](http://localhost:8501) in your browser

2. **Upload a Dataset**
   - Use the upload section at the top of the page
   - Supported formats: CSV (`.csv`), Excel (`.xlsx`, `.xls`)
   - Files are automatically parsed, cleaned, and schema-detected

3. **Create a Chart**
   - Select a chart type from the horizontal toolbar (Bar, Line, Pie, Area, Scatter, Stacked Bar, Grouped Bar, Table)
   - Configure in the left sidebar:
     - **X-Axis:** Choose a categorical column
     - **Y-Axis:** Choose a numerical column
     - **Color Dimension:** Optional grouping dimension
     - **Aggregation:** Sum, Mean, Count (for numerical aggregations)
     - **Sort Order:** Ascending or Descending
   - Click **Generate Preview** to visualize the chart

4. **Add to Dashboard**
   - Click **Add To Dashboard** to append the chart
   - Charts appear in a 2-column grid at the bottom

5. **Save Dashboard**
   - Name your dashboard in the input field
   - Click **Save Dashboard** to persist as a JSON file in `saved_dashboards/`

6. **Load Dashboard**
   - Use the **Load Saved Dashboard** dropdown to retrieve previously saved dashboards

### Example Use Cases

- **Sales Analysis:** Upload monthly sales data, create bar charts by product, pie charts by region
- **Financial Reporting:** Aggregate revenue, expenses, and profit margins with line charts
- **Inventory Management:** Track stock levels across warehouses using stacked bar charts
- **Survey Analysis:** Visualize survey responses with grouped bar charts and pie charts

## API Documentation

### Base URL
- **Development:** `http://127.0.0.1:8000`
- **Swagger UI:** `http://127.0.0.1:8000/docs` (interactive API explorer)
- **ReDoc:** `http://127.0.0.1:8000/redoc` (API reference documentation)

## Tech Stack

| Category | Technology | Purpose |
|----------|-----------|---------|
| **API Framework** | FastAPI | Async REST endpoints with automatic OpenAPI docs |
| **ASGI Server** | Uvicorn | Serves the FastAPI app in development and production |
| **Validation** | Pydantic | Type-safe request/response models and serialisation |
| **Data Processing** | Pandas + NumPy | DataFrame operations, aggregation, schema detection |
| **Excel Support** | openpyxl | Read `.xlsx` / `.xls` files via Pandas |
| **Charting** | Plotly | Interactive browser-based visualisations |
| **Frontend** | Streamlit | Single-page data app with widgets and Plotly integration |
| **HTTP Client** | Requests | Frontend → Backend API communication |

## License & Attribution

This project is provided as-is for educational and personal use. 

**Built with:**
- [FastAPI](https://fastapi.tiangolo.com/) — Modern, fast API framework
- [Streamlit](https://streamlit.io/) — Rapid data app development
- [Plotly](https://plotly.com/) — Interactive visualizations
- [Pandas](https://pandas.pydata.org/) — Data manipulation

## Support & Questions

For issues, questions, or suggestions:
1. Check the [Troubleshooting](#troubleshooting) section above
2. Review API documentation at `http://127.0.0.1:8000/docs`
3. Check project structure and code comments in `backend/routes/` and `frontend/`
4. Ensure all dependencies are properly installed: `pip list | grep -E "fastapi|streamlit|pandas|plotly"`

## Roadmap & Future Enhancements

- [ ] User authentication and multi-user support
- [ ] Database integration (PostgreSQL/MongoDB) for persistent data storage
- [ ] Advanced analytics (forecasting, anomaly detection)
- [ ] Real-time data refresh/streaming support
- [ ] Custom dashboard themes and styling
- [ ] Export dashboards to PDF/PowerPoint
- [ ] Scheduled report generation and email delivery
- [ ] REST API rate limiting and caching
- [ ] Docker containerization for easy deployment

---

**Last Updated:** May 2026  
**Maintained By:** DataSage Contributors  
**Status:** Active Development
