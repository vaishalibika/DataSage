import io
import json
from pathlib import Path
from typing import Any, List, Optional, Tuple

import pandas as pd

DASHBOARD_DIR = Path(__file__).resolve().parent.parent / "saved_dashboards"
DASHBOARD_DIR.mkdir(parents=True, exist_ok=True)


def read_file(filename: str, content: bytes) -> pd.DataFrame:
    filename = filename.lower()

    if filename.endswith(".csv"):
        return pd.read_csv(io.BytesIO(content))

    if filename.endswith(".xlsx") or filename.endswith(".xls"):
        return pd.read_excel(io.BytesIO(content))

    raise ValueError("Only CSV and Excel files are supported.")


def prepare_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df.columns = [str(col).strip() for col in df.columns]
    df = df.drop_duplicates()

    for col in df.columns:
        if pd.api.types.is_object_dtype(df[col]):
            df[col] = df[col].fillna("Unknown")

    return df


def detect_schema(df: pd.DataFrame) -> dict[str, str]:
    schema: dict[str, str] = {}

    for col in df.columns:
        if pd.api.types.is_numeric_dtype(df[col]):
            schema[col] = "numeric"
        elif pd.api.types.is_datetime64_any_dtype(df[col]):
            schema[col] = "datetime"
        else:
            converted = pd.to_datetime(df[col], errors="coerce")
            if converted.notna().sum() >= max(1, int(len(df) * 0.8)):
                schema[col] = "datetime"
            else:
                schema[col] = "categorical"

    return schema


def make_json_safe(df: pd.DataFrame) -> pd.DataFrame:
    result = df.copy()

    for col in result.columns:
        if pd.api.types.is_datetime64_any_dtype(result[col]):
            result[col] = result[col].dt.strftime("%Y-%m-%d")
        elif str(result[col].dtype) == "category":
            result[col] = result[col].astype(str)

    return result


def validate_columns_exist(df: pd.DataFrame, columns: List[Optional[str]]) -> None:
    missing = [col for col in columns if col and col not in df.columns]
    if missing:
        raise ValueError(f"Columns not found: {', '.join(missing)}")


def aggregate_values(
    df: pd.DataFrame,
    group_cols: List[str],
    y_cols: List[str],
    aggregation: str,
) -> pd.DataFrame:
    work_df = df.copy()

    for col in y_cols:
        work_df[col] = pd.to_numeric(work_df[col], errors="coerce")

    if aggregation == "sum":
        result = work_df.groupby(group_cols, dropna=False, as_index=False)[y_cols].sum()
    elif aggregation == "mean":
        result = work_df.groupby(group_cols, dropna=False, as_index=False)[y_cols].mean()
    elif aggregation == "count":
        result = work_df.groupby(group_cols, dropna=False, as_index=False)[y_cols].count()
    else:
        raise ValueError("Aggregation must be one of: sum, mean, count")

    return result


def get_x_order_from_long(
    long_df: pd.DataFrame,
    x: str,
    sort_by: str,
    sort_type: str,
) -> List[Any]:
    ascending = sort_type == "asc"

    if sort_by == "y":
        order = (
            long_df.groupby(x, dropna=False)["value"]
            .sum()
            .sort_values(ascending=ascending)
            .index
            .tolist()
        )
    else:
        order = sorted(long_df[x].dropna().astype(str).unique().tolist(), reverse=not ascending)

    return order


def get_x_order_from_wide(
    df: pd.DataFrame,
    x: str,
    y_cols: List[str],
    sort_by: str,
    sort_type: str,
) -> List[Any]:
    ascending = sort_type == "asc"

    if sort_by == "y":
        temp_df = df.copy()
        temp_df["_total_"] = temp_df[y_cols].sum(axis=1, numeric_only=True)
        order = temp_df.sort_values("_total_", ascending=ascending)[x].tolist()
    else:
        order = df.sort_values(x, ascending=ascending)[x].tolist()

    return order


def build_multi_y_long_data(
    df: pd.DataFrame,
    x: str,
    y_cols: List[str],
    color: Optional[str],
    aggregation: str,
    sort_by: str,
    sort_type: str,
) -> Tuple[pd.DataFrame, List[Any]]:
    group_cols = [x]
    if color:
        group_cols.append(color)

    grouped_df = aggregate_values(df, group_cols, y_cols, aggregation)

    long_df = grouped_df.melt(
        id_vars=group_cols,
        value_vars=y_cols,
        var_name="measure",
        value_name="value",
    )

    long_df["value"] = pd.to_numeric(long_df["value"], errors="coerce").fillna(0)

    if color:
        long_df["series"] = (
            long_df[color].astype(str) + " | " + long_df["measure"].astype(str)
        )
    else:
        long_df["series"] = long_df["measure"].astype(str)

    x_order = get_x_order_from_long(long_df, x, sort_by, sort_type)
    long_df[x] = pd.Categorical(long_df[x], categories=x_order, ordered=True)
    long_df = long_df.sort_values(by=[x, "series"])

    return make_json_safe(long_df), x_order


def build_single_visual_data(
    df: pd.DataFrame,
    chart_type: str,
    x: str,
    y: str,
    color: Optional[str],
    aggregation: str,
    sort_by: str,
    sort_type: str,
) -> Tuple[pd.DataFrame, List[Any]]:
    if chart_type == "scatter":
        cols = [x, y]
        if color:
            cols.append(color)

        scatter_df = df[cols].copy()
        scatter_df[y] = pd.to_numeric(scatter_df[y], errors="coerce")
        scatter_df = scatter_df.dropna(subset=[y])

        ascending = sort_type == "asc"
        if sort_by == "y":
            scatter_df = scatter_df.sort_values(by=y, ascending=ascending)
        else:
            scatter_df = scatter_df.sort_values(by=x, ascending=ascending)

        return make_json_safe(scatter_df), []

    group_cols = [x]
    if color and chart_type in ["bar", "line", "area", "table"]:
        group_cols.append(color)

    result_df = aggregate_values(df, group_cols, [y], aggregation)

    summary_df = aggregate_values(df, [x], [y], aggregation)
    x_order = get_x_order_from_wide(summary_df, x, [y], sort_by, sort_type)

    result_df[x] = pd.Categorical(result_df[x], categories=x_order, ordered=True)
    result_df = result_df.sort_values(by=x)

    return make_json_safe(result_df), x_order


def build_insight(
    chart_type: str,
    x: str,
    y_cols: List[str],
    data_df: pd.DataFrame,
) -> str:
    if data_df.empty:
        return "No data available after processing."

    if chart_type in ["grouped_bar", "stacked_bar"]:
        total_df = data_df.groupby(x, dropna=False)["value"].sum().reset_index()
        top_row = total_df.sort_values("value", ascending=False).iloc[0]
        return f"Highest combined value is for {top_row[x]} with total {round(float(top_row['value']), 2)}."

    y = y_cols[0]
    if y in data_df.columns:
        top_row = data_df.sort_values(y, ascending=False).iloc[0]
        return f"Highest {y} is for {top_row[x]} with value {round(float(top_row[y]), 2)}."

    return "Chart generated successfully."


def build_chart_payload(request, df: pd.DataFrame, schema: dict[str, str]) -> dict[str, Any]:
    validate_columns_exist(df, [request.x, request.color] + request.y)

    if request.chart_type in ["grouped_bar", "stacked_bar"]:
        if len(request.y) < 2:
            raise ValueError("Grouped Bar and Stacked Bar need at least 2 Y-axis columns.")

        for col in request.y:
            if schema.get(col) != "numeric":
                raise ValueError(f"{col} must be numeric.")

        data_df, x_order = build_multi_y_long_data(
            df=df,
            x=request.x,
            y_cols=request.y,
            color=request.color,
            aggregation=request.aggregation,
            sort_by=request.sort_by,
            sort_type=request.sort_type,
        )

        title = f"{request.chart_type.replace('_', ' ').title()}: {', '.join(request.y)} by {request.x}"
        insight = build_insight(request.chart_type, request.x, request.y, data_df)

        return {
            "chart_type": request.chart_type,
            "x": request.x,
            "y": request.y,
            "color": request.color,
            "aggregation": request.aggregation,
            "sort_by": request.sort_by,
            "sort_type": request.sort_type,
            "title": title,
            "data_mode": "long",
            "data": data_df.to_dict(orient="records"),
            "x_order": x_order,
            "insight": insight,
        }

    if not request.y:
        raise ValueError("Please select at least 1 Y-axis column.")

    y = request.y[0]
    if schema.get(y) != "numeric":
        raise ValueError(f"{y} must be numeric.")

    data_df, x_order = build_single_visual_data(
        df=df,
        chart_type=request.chart_type,
        x=request.x,
        y=y,
        color=request.color,
        aggregation=request.aggregation,
        sort_by=request.sort_by,
        sort_type=request.sort_type,
    )

    title = f"{request.chart_type.replace('_', ' ').title()}: {y} by {request.x}"
    insight = build_insight(request.chart_type, request.x, [y], data_df)

    return {
        "chart_type": request.chart_type,
        "x": request.x,
        "y": [y],
        "color": request.color,
        "aggregation": request.aggregation,
        "sort_by": request.sort_by,
        "sort_type": request.sort_type,
        "title": title,
        "data_mode": "wide",
        "data": data_df.to_dict(orient="records"),
        "x_order": x_order,
        "insight": insight,
    }


def save_dashboard(dashboard_name: str, charts: List[dict[str, Any]]) -> None:
    file_path = DASHBOARD_DIR / f"{dashboard_name}.json"
    with open(file_path, "w", encoding="utf-8") as file:
        json.dump({"dashboard_name": dashboard_name, "charts": charts}, file, indent=2)


def load_dashboard(dashboard_name: str) -> dict[str, Any]:
    file_path = DASHBOARD_DIR / f"{dashboard_name}.json"

    if not file_path.exists():
        raise FileNotFoundError("Dashboard not found.")

    with open(file_path, "r", encoding="utf-8") as file:
        return json.load(file)
