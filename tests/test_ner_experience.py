from utils.ner_extractor import NERExtractor


def test_age_is_not_counted_as_experience():
    text = "Charlie Brown\nAge: 20 years old\nSkills: HTML, CSS"
    assert NERExtractor().extract_experience_years(text) == 0


def test_professional_experience_is_detected():
    text = "Experience: 5 years of experience as a Python Developer"
    assert NERExtractor().extract_experience_years(text) == 5
