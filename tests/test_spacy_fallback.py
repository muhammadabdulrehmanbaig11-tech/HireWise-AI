import models.text_preprocessor as text_preprocessor
import utils.ner_extractor as ner_extractor
from models.text_preprocessor import TextPreprocessor
from utils.ner_extractor import NERExtractor


def test_text_preprocessor_regex_fallback(monkeypatch):
    monkeypatch.setattr(text_preprocessor, "nlp", None)
    monkeypatch.setattr(text_preprocessor, "USE_SPACY", False)
    processor = TextPreprocessor()
    cleaned, tokens, skills = processor.preprocess("John Doe uses Python, SQL, and Docker.")
    assert "python" in skills
    assert "sql" in skills
    assert "docker" in skills
    assert "python" in tokens


def test_ner_fallback(monkeypatch):
    monkeypatch.setattr(ner_extractor, "nlp", None)
    extractor = NERExtractor()
    text = "John Doe\nProject Manager\nHe worked on Project Alpha and Project Beta."
    assert extractor.extract_name(text) == "John Doe"
    assert isinstance(extractor.extract_projects(text), list)
