import pytest
import os
import tempfile
from models.resume_parser import ResumeParser

def test_parse_txt():
    parser = ResumeParser()
    with tempfile.NamedTemporaryFile(mode='w+', delete=False, suffix='.txt', encoding='utf-8') as tmp:
        tmp.write("John Doe\nPython Developer\nExperience: 5 years\n")
        tmp_path = tmp.name
        
    try:
        text, error = parser.parse(tmp_path)
        assert error is None
        assert "John Doe" in text
        assert "Python Developer" in text
    finally:
        os.unlink(tmp_path)

def test_parse_invalid_extension():
    parser = ResumeParser()
    with tempfile.NamedTemporaryFile(mode='w+', delete=False, suffix='.xyz') as tmp:
        tmp_path = tmp.name
        
    try:
        text, error = parser.parse(tmp_path)
        assert text is None
        assert "Unsupported file type" in error
    finally:
        os.unlink(tmp_path)
