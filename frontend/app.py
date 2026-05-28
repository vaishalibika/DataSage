import copy

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import requests
import streamlit as st

BACKEND_URL = "http://127.0.0.1:8000"

# ── Accent palette (Power BI inspired) ──────────────────────────────────
ACCENT = "#4B8BBE"
ACCENT_LIGHT = "#6AAFE6"
BG_CARD = "#1E1E2F"
BG_DARK = "#0E1117"
TEXT_MUTED = "#8B8FA3"
PLOTLY_TEMPLATE = "plotly_dark"
PLOTLY_COLORS = px.colors.qualitative.Set2

CHART_TYPES = {
    "Bar": "bar",
    "Grouped Bar": "grouped_bar",
    "Stacked Bar": "stacked_bar",
    "Line": "line",
    "Area": "area",
    "Pie": "pie",
    "Scatter": "scatter",
    "Table": "table",
}


# ── Custom CSS ──────────────────────────────────────────────────────────
def inject_custom_css() -> None:
    st.markdown(
        """
        <style>
        /* ---- Global ---- */
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

        html, body {
        font-family: 'Inter', sans-serif;
        }
        .material-icons,
        .material-icons-outlined,
        .material-symbols-outlined,
        .material-symbols-rounded {
            font-family: 'Material Icons', 'Material Symbols Outlined', 'Material Symbols Rounded', sans-serif !important;
        }

        /* Hide default Streamlit header & footer */
        #MainMenu {visibility: hidden;}
        header[data-testid="stHeader"] {
            display: none !important;
            height: 0 !important;
            min-height: 0 !important;
            padding: 0 !important;
            margin: 0 !important;
        }
        footer {visibility: hidden;}

        /* Hide sidebar collapse button (shows broken "keyboard_double" text) */
        button[kind="headerNoPadding"],
        [data-testid="stSidebar"] button[kind="header"],
        [data-testid="collapsedControl"],
        section[data-testid="stSidebar"] > div:first-child > button,
        .stSidebar [data-testid="stSidebarCollapseButton"],
        [data-testid="stSidebarCollapsedControl"] {
            display: none !important;
        }

        /* Remove top padding in sidebar created by the hidden button */
        section[data-testid="stSidebar"] > div:first-child {
            padding-top: 0.5rem;
        }

        /* ---- Sidebar logo ---- */
        .sidebar-logo {
            padding: 1rem 0.5rem 1.2rem 0.5rem;
            margin-bottom: 0.8rem;
            border-bottom: 1px solid #2A2D4A;
            text-align: center;
        }
        .sidebar-logo-text {
            font-size: 1.5rem;
            font-weight: 700;
            color: #FFFFFF;
            letter-spacing: -0.02em;
        }
        .sidebar-logo-text span {
            color: #4B8BBE;
        }
        .sidebar-logo-sub {
            font-size: 0.7rem;
            color: #8B8FA3;
            text-transform: uppercase;
            letter-spacing: 0.12em;
            margin-top: 0.2rem;
        }

        /* Fix file uploader styling in sidebar */
        section[data-testid="stSidebar"] [data-testid="stFileUploader"] {
            background: rgba(30, 30, 47, 0.5);
            border: 1px dashed #2A2D4A;
            border-radius: 10px;
            padding: 0.6rem;
        }
        section[data-testid="stSidebar"] [data-testid="stFileUploader"] button {
            background: #4B8BBE !important;
            color: white !important;
            border: none !important;
            border-radius: 6px !important;
            font-size: 0.8rem !important;
            min-width: 100% !important;
            width: 100% !important;
        }
        /* Hide the broken material icon inside the upload button */
        [data-testid="stFileUploaderDropzone"] button {
            font-size: 0 !important;
        }
        [data-testid="stFileUploaderDropzone"] button::after {
            content: "Browse Files";
            font-size: 0.85rem !important;
        }
        [data-testid="stFileUploaderDropzone"] button span {
            display: none !important;
        }
        section[data-testid="stSidebar"] [data-testid="stFileUploader"] [data-testid="stBaseButton-secondary"] {
            width: 100% !important;
        }
        /* Ensure uploader label text doesn't overlap */
        section[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] {
            display: flex;
            flex-direction: column;
            align-items: stretch;
            gap: 0.5rem;
        }
        section[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] > div {
            width: 100%;
        }
        section[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] small {
            display: block;
            text-align: center;
        }

        /* ---- Sidebar ---- */
        section[data-testid="stSidebar"] {
            background: linear-gradient(180deg, #12142A 0%, #1A1D3A 100%);
            border-right: 1px solid #2A2D4A;
        }
        section[data-testid="stSidebar"] .stMarkdown h1,
        section[data-testid="stSidebar"] .stMarkdown h2,
        section[data-testid="stSidebar"] .stMarkdown h3 {
            color: #E2E8F0;
        }
        section[data-testid="stSidebar"] label {
            color: #A0AEC0 !important;
            font-weight: 500;
            font-size: 0.82rem;
            text-transform: uppercase;
            letter-spacing: 0.04em;
        }

        /* ---- Top navbar ---- */
        .navbar {
            background: linear-gradient(90deg, #12142A 0%, #1A1D3A 50%, #12142A 100%);
            border-bottom: 2px solid #4B8BBE;
            padding: 0.8rem 1.5rem;
            margin: 0 0 1.5rem 0;
            display: flex;
            align-items: center;
            gap: 1rem;
            border-radius: 8px;
        }
        .navbar-brand {
            font-size: 1.6rem;
            font-weight: 700;
            color: #FFFFFF;
            letter-spacing: -0.02em;
        }
        .navbar-brand span {
            color: #4B8BBE;
        }
        .navbar-sub {
            font-size: 0.85rem;
            color: #8B8FA3;
            margin-left: 0.5rem;
        }

        /* ---- Metric cards ---- */
        .metric-row {
            display: flex;
            gap: 1rem;
            margin-bottom: 1.2rem;
        }
        .metric-card {
            flex: 1;
            background: linear-gradient(135deg, #1E1E2F 0%, #262840 100%);
            border: 1px solid #2A2D4A;
            border-radius: 12px;
            padding: 1.1rem 1.3rem;
            text-align: center;
            transition: transform 0.15s, box-shadow 0.15s;
        }
        .metric-card:hover {
            transform: translateY(-2px);
            box-shadow: 0 6px 20px rgba(75, 139, 190, 0.15);
        }
        .metric-value {
            font-size: 1.8rem;
            font-weight: 700;
            color: #4B8BBE;
            line-height: 1.2;
        }
        .metric-label {
            font-size: 0.78rem;
            color: #8B8FA3;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            margin-top: 0.3rem;
        }

        /* ---- Section headers ---- */
        .section-header {
            font-size: 1.05rem;
            font-weight: 600;
            color: #E2E8F0;
            margin: 1.5rem 0 0.8rem 0;
            padding-bottom: 0.4rem;
            border-bottom: 2px solid #4B8BBE;
            display: inline-block;
        }

        /* ---- Chart type pills ---- */
        .chart-pill-row {
            display: flex;
            flex-wrap: wrap;
            gap: 0.5rem;
            margin-bottom: 1rem;
        }

        /* ---- Card wrapper for chart preview / dashboard tiles ---- */
        .chart-card {
            background: #1E1E2F;
            border: 1px solid #2A2D4A;
            border-radius: 12px;
            padding: 1rem 1.2rem;
            margin-bottom: 1rem;
        }
        .chart-card-title {
            font-size: 0.9rem;
            font-weight: 600;
            color: #E2E8F0;
            margin-bottom: 0.5rem;
        }

        /* ---- Insight badge ---- */
        .insight-badge {
            display: inline-block;
            background: rgba(75, 139, 190, 0.15);
            border: 1px solid rgba(75, 139, 190, 0.3);
            color: #6AAFE6;
            border-radius: 8px;
            padding: 0.45rem 0.9rem;
            font-size: 0.82rem;
            margin-bottom: 0.8rem;
        }

        /* ---- Upload area ---- */
        .upload-zone {
            background: #1E1E2F;
            border: 2px dashed #2A2D4A;
            border-radius: 12px;
            padding: 2rem;
            text-align: center;
            transition: border-color 0.2s;
        }
        .upload-zone:hover {
            border-color: #4B8BBE;
        }

        /* ---- Buttons ---- */
        .stButton > button {
            border-radius: 8px;
            font-weight: 600;
            font-size: 0.85rem;
            padding: 0.55rem 1.2rem;
            transition: all 0.15s;
        }
        div[data-testid="stSidebar"] .stButton > button {
            background: linear-gradient(135deg, #4B8BBE 0%, #3A7CA5 100%);
            color: white;
            border: none;
        }
        div[data-testid="stSidebar"] .stButton > button:hover {
            background: linear-gradient(135deg, #6AAFE6 0%, #4B8BBE 100%);
            box-shadow: 0 4px 14px rgba(75, 139, 190, 0.35);
        }

        /* ---- Data table ---- */
        .stDataFrame {
            border-radius: 10px;
            overflow: hidden;
        }

        /* ---- Tabs ---- */
        .stTabs [data-baseweb="tab-list"] {
            gap: 0;
            border-bottom: 2px solid #2A2D4A;
        }
        .stTabs [data-baseweb="tab"] {
            padding: 0.6rem 1.4rem;
            font-weight: 500;
            color: #8B8FA3;
        }
        .stTabs [aria-selected="true"] {
            color: #4B8BBE !important;
            border-bottom: 2px solid #4B8BBE;
        }

        /* ---- Expander / Details ---- */
        details {
            background: #1E1E2F;
            border: 1px solid #2A2D4A;
            border-radius: 10px;
            padding: 0.3rem;
        }

        /* ---- File status chip ---- */
        .file-chip {
            display: inline-flex;
            align-items: center;
            gap: 0.4rem;
            background: rgba(75,139,190,0.12);
            border: 1px solid rgba(75,139,190,0.25);
            border-radius: 20px;
            padding: 0.35rem 0.9rem;
            font-size: 0.82rem;
            color: #6AAFE6;
            margin-bottom: 0.8rem;
        }

        /* ---- Empty state ---- */
        .empty-state {
            text-align: center;
            padding: 4rem 2rem;
            color: #8B8FA3;
        }
        .empty-state-text {
            font-size: 1.1rem;
            font-weight: 500;
            color: #A0AEC0;
        }
        .empty-state-sub {
            font-size: 0.85rem;
            color: #6B7280;
            margin-top: 0.3rem;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


# ── State ───────────────────────────────────────────────────────────────
def init_state() -> None:
    defaults = {
        "dataset_id": None,
        "columns": [],
        "schema": {},
        "preview": [],
        "current_chart": None,
        "dashboard_charts": [],
        "uploaded_filename": "",
        "rows": 0,
        "loaded_dashboard_name": "",
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


# ── Backend helpers ─────────────────────────────────────────────────────
def upload_file_to_backend(uploaded_file) -> None:
    files = {
        "file": (
            uploaded_file.name,
            uploaded_file.getvalue(),
            uploaded_file.type or "application/octet-stream",
        )
    }
    response = requests.post(f"{BACKEND_URL}/upload", files=files, timeout=60)
    response.raise_for_status()
    data = response.json()

    st.session_state.dataset_id = data["dataset_id"]
    st.session_state.columns = data["columns"]
    st.session_state.schema = data["schema"]
    st.session_state.preview = data["preview"]
    st.session_state.uploaded_filename = data["filename"]
    st.session_state.rows = data["rows"]
    st.session_state.current_chart = None
    st.session_state.dashboard_charts = []


def load_dataset_by_id(dataset_id: str) -> None:
    response = requests.get(f"{BACKEND_URL}/dataset/{dataset_id}", timeout=60)
    response.raise_for_status()
    data = response.json()

    st.session_state.dataset_id = data["dataset_id"]
    st.session_state.columns = data["columns"]
    st.session_state.schema = data["schema"]
    st.session_state.preview = data["preview"]
    st.session_state.uploaded_filename = data["filename"]
    st.session_state.rows = data["rows"]
    st.session_state.current_chart = None
    st.session_state.dashboard_charts = []


def fetch_upload_history() -> list[dict]:
    try:
        response = requests.get(f"{BACKEND_URL}/history", timeout=10)
        response.raise_for_status()
        return response.json()
    except Exception:
        return []


def fetch_dashboard_list() -> list[str]:
    try:
        response = requests.get(f"{BACKEND_URL}/dashboard/list", timeout=10)
        response.raise_for_status()
        return response.json()
    except Exception:
        return []


def save_dashboard_to_backend(name: str, charts: list[dict]) -> str:
    response = requests.post(
        f"{BACKEND_URL}/dashboard/save",
        json={"dashboard_name": name, "charts": charts},
        timeout=60,
    )
    response.raise_for_status()
    return response.json().get("message", "Saved.")


def load_dashboard_from_backend(name: str) -> list[dict]:
    response = requests.get(f"{BACKEND_URL}/dashboard/load/{name}", timeout=60)
    response.raise_for_status()
    return response.json().get("charts", [])


def generate_chart_request(payload: dict) -> None:
    response = requests.post(f"{BACKEND_URL}/chart", json=payload, timeout=60)
    if response.status_code != 200:
        try:
            detail = response.json().get("detail", "Unknown backend error")
        except Exception:
            detail = response.text
        raise Exception(detail)
    st.session_state.current_chart = response.json()


# ── Chart styling helper ────────────────────────────────────────────────
def _style_fig(fig: go.Figure) -> go.Figure:
    fig.update_layout(
        template=PLOTLY_TEMPLATE,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, sans-serif", color="#C8CCD8"),
        title_font=dict(size=15, color="#E2E8F0"),
        margin=dict(l=40, r=20, t=50, b=40),
        legend=dict(
            bgcolor="rgba(0,0,0,0)",
            font=dict(size=11, color="#A0AEC0"),
        ),
        xaxis=dict(gridcolor="#2A2D4A", zerolinecolor="#2A2D4A"),
        yaxis=dict(gridcolor="#2A2D4A", zerolinecolor="#2A2D4A"),
    )
    return fig


# ── Render chart ────────────────────────────────────────────────────────
def render_chart(chart_payload: dict, key_prefix: str = "chart") -> None:
    chart_type = chart_payload["chart_type"]
    x = chart_payload["x"]
    y = chart_payload["y"]
    color = chart_payload.get("color")
    data_df = pd.DataFrame(chart_payload["data"])
    x_order = chart_payload.get("x_order", [])

    fig = None

    if chart_type in ["grouped_bar", "stacked_bar"]:
        barmode = "group" if chart_type == "grouped_bar" else "relative"
        fig = px.bar(
            data_df, x=x, y="value", color="series", barmode=barmode,
            title=chart_payload["title"],
            color_discrete_sequence=PLOTLY_COLORS,
            category_orders={x: x_order} if x_order else None,
        )
        if x_order:
            fig.update_xaxes(categoryorder="array", categoryarray=x_order)
        _style_fig(fig)
        st.plotly_chart(fig, use_container_width=True, key=f"{key_prefix}_plot")
        with st.expander("View data table"):
            st.dataframe(data_df, use_container_width=True)
        return

    y_col = y[0]

    if chart_type == "bar":
        fig = px.bar(
            data_df, x=x, y=y_col, color=color if color else None,
            title=chart_payload["title"], color_discrete_sequence=PLOTLY_COLORS,
            category_orders={x: x_order} if x_order else None,
        )
        if x_order:
            fig.update_xaxes(categoryorder="array", categoryarray=x_order)

    elif chart_type == "line":
        fig = px.line(
            data_df, x=x, y=y_col, color=color if color else None,
            title=chart_payload["title"], markers=True,
            color_discrete_sequence=PLOTLY_COLORS,
            category_orders={x: x_order} if x_order else None,
        )
        if x_order:
            fig.update_xaxes(categoryorder="array", categoryarray=x_order)

    elif chart_type == "area":
        fig = px.area(
            data_df, x=x, y=y_col, color=color if color else None,
            title=chart_payload["title"], color_discrete_sequence=PLOTLY_COLORS,
            category_orders={x: x_order} if x_order else None,
        )
        if x_order:
            fig.update_xaxes(categoryorder="array", categoryarray=x_order)

    elif chart_type == "pie":
        fig = px.pie(
            data_df, names=x, values=y_col,
            title=chart_payload["title"], color_discrete_sequence=PLOTLY_COLORS,
            hole=0.4,
        )

    elif chart_type == "scatter":
        fig = px.scatter(
            data_df, x=x, y=y_col, color=color if color else None,
            title=chart_payload["title"], color_discrete_sequence=PLOTLY_COLORS,
        )

    elif chart_type == "table":
        st.dataframe(data_df, use_container_width=True)
        return

    if fig:
        _style_fig(fig)
        st.plotly_chart(fig, use_container_width=True, key=f"{key_prefix}_plot")
        with st.expander("View data table"):
            st.dataframe(data_df, use_container_width=True)


# ════════════════════════════════════════════════════════════════════════
#  PAGE CONFIG & SETUP
# ════════════════════════════════════════════════════════════════════════
init_state()
st.set_page_config(page_title="DataSage BI", layout="wide")
inject_custom_css()

# ── Top navbar ──────────────────────────────────────────────────────────
st.markdown(
    """
    <div class="navbar">
        <div class="navbar-brand">Data<span>Sage</span></div>
        <div class="navbar-sub">Business Intelligence Studio</div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ════════════════════════════════════════════════════════════════════════
#  SIDEBAR — Data source + Visual config
# ════════════════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown(
        """
        <div class="sidebar-logo">
            <div class="sidebar-logo-text">Data<span>Sage</span></div>
            <div class="sidebar-logo-sub">BI Studio</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown("### Data Source")

    uploaded_file = st.file_uploader(
        "Upload CSV or Excel",
        type=["csv", "xlsx", "xls"],
        label_visibility="collapsed",
    )

    if st.button("Upload Dataset", use_container_width=True):
        if uploaded_file is None:
            st.warning("Select a file first.")
        else:
            try:
                upload_file_to_backend(uploaded_file)
                st.success("Dataset loaded!")
            except Exception as error:
                st.error(f"Upload failed: {error}")

    # ── Upload history (last 10) ────────────────────────────────────
    history = fetch_upload_history()
    if history:
        st.markdown("---")
        st.markdown("### Recent Uploads")
        history_options = {
            f"{h['filename']}  ({h['rows']} rows)": h["dataset_id"]
            for h in history
        }
        selected_history = st.selectbox(
            "Switch dataset",
            options=[""] + list(history_options.keys()),
            format_func=lambda v: "-- select --" if v == "" else v,
            key="history_select",
            label_visibility="collapsed",
        )
        if st.button("Load Selected", use_container_width=True):
            if selected_history and selected_history in history_options:
                try:
                    load_dataset_by_id(history_options[selected_history])
                    st.success("Dataset loaded!")
                    st.rerun()
                except Exception as error:
                    st.error(f"Failed: {error}")

    if st.session_state.dataset_id:
        st.markdown(
            f'<div class="file-chip">{st.session_state.uploaded_filename}</div>',
            unsafe_allow_html=True,
        )

        st.markdown("---")
        st.markdown("### Visualization")

        columns = st.session_state.columns
        schema = st.session_state.schema
        numeric_cols = [c for c, d in schema.items() if d == "numeric"]
        color_cols = [c for c, d in schema.items() if d in ["categorical", "datetime"]]

        chart_type_label = st.selectbox(
            "Chart Type",
            options=list(CHART_TYPES.keys()),
        )
        selected_chart_type = CHART_TYPES[chart_type_label]

        x_axis = st.selectbox(
            "X-Axis",
            options=columns,
            key=f"x_axis_{st.session_state.dataset_id}",
        )

        if selected_chart_type in ["grouped_bar", "stacked_bar"]:
            default_y = numeric_cols[:2] if len(numeric_cols) >= 2 else numeric_cols
            y_axis = st.multiselect(
                "Y-Axis",
                options=numeric_cols,
                default=default_y,
                key=f"y_axis_{st.session_state.dataset_id}_{selected_chart_type}",
            )
        else:
            y_single = (
                st.selectbox(
                    "Y-Axis",
                    options=numeric_cols,
                    key=f"y_single_{st.session_state.dataset_id}_{selected_chart_type}",
                )
                if numeric_cols
                else None
            )
            y_axis = [y_single] if y_single else []

        color_options = [None] + [c for c in color_cols if c != x_axis]
        color = st.selectbox(
            "Color / Legend",
            options=color_options,
            format_func=lambda v: "None" if v is None else v,
            key=f"color_{st.session_state.dataset_id}_{selected_chart_type}",
        )

        st.markdown("---")
        st.markdown("### Settings")

        aggregation = st.selectbox("Aggregation", options=["sum", "mean", "count"])
        sort_col1, sort_col2 = st.columns(2)
        with sort_col1:
            sort_by_label = st.selectbox("Sort By", options=["X-Axis", "Y-Axis"])
        with sort_col2:
            sort_type_label = st.selectbox("Order", options=["Ascending", "Descending"])

        st.markdown("---")

        gen_col, add_col = st.columns(2)
        with gen_col:
            generate_btn = st.button("Preview", use_container_width=True)
        with add_col:
            add_btn = st.button("Add", use_container_width=True)

        if generate_btn:
            try:
                if selected_chart_type in ["grouped_bar", "stacked_bar"] and len(y_axis) < 2:
                    st.error("Select at least 2 Y-axis columns.")
                else:
                    payload = {
                        "dataset_id": st.session_state.dataset_id,
                        "chart_type": selected_chart_type,
                        "x": x_axis,
                        "y": y_axis,
                        "color": color,
                        "aggregation": aggregation,
                        "sort_by": "x" if sort_by_label == "X-Axis" else "y",
                        "sort_type": "asc" if sort_type_label == "Ascending" else "desc",
                    }
                    generate_chart_request(payload)
                    st.success("Preview ready!")
            except Exception as error:
                st.error(f"Failed: {error}")

        if add_btn:
            if st.session_state.current_chart is None:
                st.warning("Generate a preview first.")
            else:
                st.session_state.dashboard_charts.append(
                    copy.deepcopy(st.session_state.current_chart)
                )
                st.success("Added to dashboard!")

# ════════════════════════════════════════════════════════════════════════
#  MAIN CANVAS
# ════════════════════════════════════════════════════════════════════════
if st.session_state.dataset_id:
    # ── KPI metric cards ────────────────────────────────────────────────
    schema = st.session_state.schema
    num_numeric = sum(1 for v in schema.values() if v == "numeric")
    num_categorical = sum(1 for v in schema.values() if v == "categorical")
    num_datetime = sum(1 for v in schema.values() if v == "datetime")

    st.markdown(
        f"""
        <div class="metric-row">
            <div class="metric-card">
                <div class="metric-value">{st.session_state.rows:,}</div>
                <div class="metric-label">Total Rows</div>
            </div>
            <div class="metric-card">
                <div class="metric-value">{len(st.session_state.columns)}</div>
                <div class="metric-label">Columns</div>
            </div>
            <div class="metric-card">
                <div class="metric-value">{num_numeric}</div>
                <div class="metric-label">Numeric</div>
            </div>
            <div class="metric-card">
                <div class="metric-value">{num_categorical}</div>
                <div class="metric-label">Categorical</div>
            </div>
            <div class="metric-card">
                <div class="metric-value">{num_datetime}</div>
                <div class="metric-label">DateTime</div>
            </div>
            <div class="metric-card">
                <div class="metric-value">{len(st.session_state.dashboard_charts)}</div>
                <div class="metric-label">Dashboard Charts</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # ── Tabs ────────────────────────────────────────────────────────────
    tab_preview, tab_data, tab_dashboard = st.tabs(
        ["Chart Preview", "Dataset", "Dashboard"]
    )

    # ── Tab: Chart Preview ──────────────────────────────────────────────
    with tab_preview:
        if st.session_state.current_chart:
            insight = st.session_state.current_chart.get("insight", "")
            if insight:
                st.markdown(
                    f'<div class="insight-badge">Insight: {insight}</div>',
                    unsafe_allow_html=True,
                )
            render_chart(st.session_state.current_chart, key_prefix="preview")
        else:
            st.markdown(
                """
                <div class="empty-state">
                    <div class="empty-state-text">No chart generated yet</div>
                    <div class="empty-state-sub">Configure your visualization in the sidebar and click Preview</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    # ── Tab: Dataset ────────────────────────────────────────────────────
    with tab_data:
        st.markdown(
            '<div class="section-header">Data Preview (first 10 rows)</div>',
            unsafe_allow_html=True,
        )
        st.dataframe(
            pd.DataFrame(st.session_state.preview),
            use_container_width=True,
            height=420,
        )

    # ── Tab: Dashboard ──────────────────────────────────────────────────
    with tab_dashboard:
        # Save / Load controls
        save_col, load_col = st.columns(2)

        with save_col:
            dash_name = st.text_input(
                "Dashboard name",
                placeholder="my-dashboard",
                key="save_dash_name",
                label_visibility="collapsed",
            )
            if st.button("Save Dashboard", use_container_width=True):
                if not dash_name.strip():
                    st.warning("Enter a dashboard name.")
                elif not st.session_state.dashboard_charts:
                    st.warning("Add charts to the dashboard first.")
                else:
                    try:
                        msg = save_dashboard_to_backend(
                            dash_name.strip(), st.session_state.dashboard_charts
                        )
                        st.success(msg)
                    except Exception as error:
                        st.error(f"Save failed: {error}")

        with load_col:
            saved_list = fetch_dashboard_list()
            load_name = st.selectbox(
                "Load dashboard",
                options=[""] + saved_list,
                format_func=lambda v: "-- select --" if v == "" else v,
                key="load_dash_name",
                label_visibility="collapsed",
            )
            if st.button("Load Dashboard", use_container_width=True):
                if load_name:
                    try:
                        charts = load_dashboard_from_backend(load_name)
                        st.session_state.dashboard_charts = charts
                        st.success(f"Loaded '{load_name}' ({len(charts)} charts)")
                        st.rerun()
                    except Exception as error:
                        st.error(f"Load failed: {error}")

        st.markdown("---")

        if not st.session_state.dashboard_charts:
            st.markdown(
                """
                <div class="empty-state">
                    <div class="empty-state-text">Your dashboard is empty</div>
                    <div class="empty-state-sub">Generate a chart, then click Add to pin it here</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        else:
            cols = st.columns(2)
            for index, chart in enumerate(st.session_state.dashboard_charts):
                with cols[index % 2]:
                    st.markdown(
                        f'<div class="chart-card"><div class="chart-card-title">{chart["title"]}</div></div>',
                        unsafe_allow_html=True,
                    )
                    render_chart(chart, key_prefix=f"dashboard_{index}")

else:
    # ── Landing / empty state ───────────────────────────────────────────
    st.markdown(
        """
        <div class="empty-state" style="padding-top:3rem;">
            <div class="empty-state-text">Welcome to DataSage BI Studio</div>
            <div class="empty-state-sub">Upload a CSV or Excel file from the sidebar to start building charts and dashboards</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # ── Saved dashboards on landing page ────────────────────────────────
    saved_list = fetch_dashboard_list()
    if saved_list:
        st.markdown(
            '<div class="section-header">Saved Dashboards</div>',
            unsafe_allow_html=True,
        )
        cols = st.columns(3)
        for idx, name in enumerate(saved_list):
            with cols[idx % 3]:
                st.markdown(
                    f"""
                    <div class="chart-card" style="text-align:center; padding:1.5rem 1rem;">
                        <div style="font-size:1.6rem; color:#4B8BBE; margin-bottom:0.4rem;">&#9776;</div>
                        <div class="chart-card-title">{name}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                if st.button(f"Open", key=f"open_dash_{idx}", use_container_width=True):
                    try:
                        charts = load_dashboard_from_backend(name)
                        st.session_state.dashboard_charts = charts
                        st.session_state.loaded_dashboard_name = name
                        st.rerun()
                    except Exception as error:
                        st.error(f"Failed: {error}")

# ── View-only mode for loaded dashboard without dataset ─────────────────
if not st.session_state.dataset_id and st.session_state.dashboard_charts:
    dash_label = st.session_state.get("loaded_dashboard_name", "Dashboard")
    st.markdown(
        f'<div class="section-header">{dash_label}</div>',
        unsafe_allow_html=True,
    )
    cols = st.columns(2)
    for index, chart in enumerate(st.session_state.dashboard_charts):
        with cols[index % 2]:
            st.markdown(
                f'<div class="chart-card"><div class="chart-card-title">{chart["title"]}</div></div>',
                unsafe_allow_html=True,
            )
            render_chart(chart, key_prefix=f"home_dash_{index}")

    if st.button("Close Dashboard"):
        st.session_state.dashboard_charts = []
        st.session_state.loaded_dashboard_name = ""
        st.rerun()
