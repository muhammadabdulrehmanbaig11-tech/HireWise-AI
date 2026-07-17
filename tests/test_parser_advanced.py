from pathlib import Path
from models.resume_parser import ResumeParser


def test_parse_pdf_sample_exists_and_extracts():
    pdf_path = Path("samples/sample_resume_strong.pdf")
    assert pdf_path.exists(), "sample_resume_strong.pdf is required for the demo"
    text, err = ResumeParser.parse(str(pdf_path))
    assert err is None
    assert text is not None
    assert "Alice" in text


def test_parse_docx_sample_exists_and_extracts():
    docx_path = Path("samples/sample_resume_moderate.docx")
    assert docx_path.exists(), "sample_resume_moderate.docx is required for the demo"
    text, err = ResumeParser.parse(str(docx_path))
    assert err is None
    assert text is not None
    assert "Bob" in text


def test_parse_nonexistent_file():
    text, err = ResumeParser.parse("nonexistent.pdf")
    assert text is None
    assert "File not found" in err
