"""Shared helpers for candidate category labels and CSV export."""

from typing import List
import pandas as pd

REQUIRED_EXPORT_COLUMNS: List[str] = [
    "Name",
    "Email",
    "Score",
    "Category",
    "Matched Skills",
    "Missing Required Skills",
    "Missing Preferred Skills",
    "Experience Match",
    "Bias Warnings",
    "Recommendation",
]


def match_category(score: float) -> str:
    try:
        value = float(score)
    except (TypeError, ValueError):
        value = 0.0
    if value >= 80:
        return "Strong Match / Recommended for interview"
    if value >= 60:
        return "Moderate Match / Review manually"
    return "Weak Match / Low priority"


def build_export_dataframe(results_df_display: pd.DataFrame) -> pd.DataFrame:
    """Return the exact CSV report schema used in the final project demo."""
    source_cols = [
        "Name", "Email", "ATS_Total", "Category", "Matched Skills",
        "Missing Required Skills", "Missing Preferred Skills",
        "Experience_Score", "Bias Warning Details", "Recommendation"
    ]
    missing = [col for col in source_cols if col not in results_df_display.columns]
    if missing:
        raise ValueError(f"Cannot export report; missing columns: {', '.join(missing)}")
    csv_df = results_df_display[source_cols].rename(columns={
        "ATS_Total": "Score",
        "Experience_Score": "Experience Match",
        "Bias Warning Details": "Bias Warnings",
    })
    return csv_df[REQUIRED_EXPORT_COLUMNS]
