from utils.question_generator import InterviewQuestionGenerator


def test_rule_based_generation_exact_counts():
    generator = InterviewQuestionGenerator()
    generator.api_key = None
    questions = generator.generate(
        matched_skills=["python", "docker"],
        missing_skills=["kubernetes"],
        projects=["E-commerce API"],
    )
    assert len(questions["Technical"]) == 5
    assert len(questions["Behavioral"]) == 3
    assert len(questions["Skill-Gap"]) == 3
    assert len(questions["Project"]) == 2
    assert any("Python" in q for q in questions["Technical"])
    assert any("Kubernetes" in q for q in questions["Skill-Gap"])
    assert any("E-commerce API" in q for q in questions["Project"])
