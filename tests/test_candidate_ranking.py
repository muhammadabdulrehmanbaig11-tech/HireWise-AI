import pandas as pd
from utils.export_utils import match_category


def test_candidate_ranking_by_ats_total_then_match_score():
    df = pd.DataFrame({
        "Filename": ["tfidf_top.txt", "ats_top.txt", "tie_breaker.txt"],
        "Match_Score": [99.0, 70.0, 80.0],
        "ATS_Total": [55.0, 91.0, 91.0],
    })
    ranked = df.sort_values(["ATS_Total", "Match_Score"], ascending=[False, False]).reset_index(drop=True)
    ranked["Rank"] = range(1, len(ranked) + 1)
    assert ranked.loc[0, "Filename"] == "tie_breaker.txt"
    assert ranked.loc[1, "Filename"] == "ats_top.txt"
    assert ranked.loc[2, "Filename"] == "tfidf_top.txt"
    assert match_category(ranked.loc[0, "ATS_Total"]).startswith("Strong Match")
