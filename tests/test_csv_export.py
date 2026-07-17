import pandas as pd
import pytest

from utils.export_utils import REQUIRED_EXPORT_COLUMNS, build_export_dataframe, match_category


def test_match_category_thresholds():
    assert match_category(80) == "Strong Match / Recommended for interview"
    assert match_category(60) == "Moderate Match / Review manually"
    assert match_category(59.9) == "Weak Match / Low priority"


def test_csv_columns_and_mapping():
    source = pd.DataFrame({
        "Name": ["Alice"],
        "Email": ["alice@example.com"],
        "ATS_Total": [90],
        "Category": ["Strong Match / Recommended for interview"],
        "Matched Skills": ["python, sql"],
        "Missing Required Skills": [""],
        "Missing Preferred Skills": ["docker"],
        "Experience_Score": [100],
        "Bias Warning Details": [""],
        "Recommendation": ["Strong Match / Recommended for interview"],
    })
    exported = build_export_dataframe(source)
    assert list(exported.columns) == REQUIRED_EXPORT_COLUMNS
    assert exported.loc[0, "Score"] == 90
    assert exported.loc[0, "Experience Match"] == 100
    assert exported.loc[0, "Bias Warnings"] == ""


def test_csv_export_raises_when_columns_missing():
    with pytest.raises(ValueError):
        build_export_dataframe(pd.DataFrame({"Name": ["Alice"]}))
