import pytest
from utils.ats_scorer import ATSScorer

def test_ats_scoring_perfect():
    scorer = ATSScorer()
    res = scorer.compute_total_score(
        jd_required=["python", "sql"],
        jd_preferred=["aws"],
        candidate_skills=["python", "sql", "aws"],
        candidate_years=5,
        candidate_degrees=["B.S."],
        resume_text="This is a long enough resume text to pass completeness check. " * 20 + " experience education skills projects certification",
        semantic_score=100.0,
        jd_required_years=3,
        jd_requires_degree=True
    )
    # Perfect score: Req=35, Pref=10, Exp=20, Sem=20, Edu=5, Comp=10
    assert res["Req_Skills_Score"] == 100.0
    assert res["Pref_Skills_Score"] == 100.0
    assert res["Experience_Score"] == 100.0
    assert res["ATS_Total"] >= 95.0

def test_ats_scoring_missing():
    scorer = ATSScorer()
    res = scorer.compute_total_score(
        jd_required=["python", "sql"],
        jd_preferred=["aws"],
        candidate_skills=["python"], # Missing SQL, missing AWS
        candidate_years=1, # Missing years
        candidate_degrees=[],
        resume_text="Short",
        semantic_score=50.0,
        jd_required_years=3,
        jd_requires_degree=True
    )
    assert res["Req_Skills_Score"] == 50.0 # 1 out of 2
    assert res["Pref_Skills_Score"] == 0.0 # 0 out of 1
    assert res["Education_Score"] == 30.0 # No degree
