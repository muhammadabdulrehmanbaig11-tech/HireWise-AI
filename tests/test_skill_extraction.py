import pytest
from utils.skill_extractor import SkillExtractor

def test_skill_extraction_normalization():
    extractor = SkillExtractor()
    text = "I have experience with Machine-Learning, ML, Node, and AWS."
    skills = extractor.extract_skills_from_text(text)
    
    assert "machine learning" in skills
    assert "aws" in skills

def test_jd_skills_split():
    extractor = SkillExtractor()
    jd = """
    We are looking for a software engineer.
    Required:
    - Python
    - SQL
    
    Nice to have:
    - AWS
    - Docker
    """
    
    res = extractor.extract_jd_skills(jd)
    assert "python" in res["required"]
    assert "sql" in res["required"]
    assert "aws" in res["preferred"]
    assert "docker" in res["preferred"]
    assert "python" not in res["preferred"]

def test_jd_mixed_required_preferred_same_line():
    extractor = SkillExtractor()
    res = extractor.extract_jd_skills("Required Python, Preferred AWS")
    assert res["required"] == ["python"]
    assert res["preferred"] == ["aws"]
