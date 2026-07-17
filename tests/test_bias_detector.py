import pytest
from utils.bias_detector import BiasDetector

def test_bias_detection():
    detector = BiasDetector()
    text = "Candidate is a 25 years old single male from India. Includes a photo."
    warnings = detector.detect_bias(text)
    
    assert any("Age" in w for w in warnings)
    assert any("Marital Status" in w for w in warnings)
    assert any("Gender / Sex" in w for w in warnings)
    assert any("Photo" in w for w in warnings)

def test_no_bias():
    detector = BiasDetector()
    text = "Experienced software engineer with 5 years in Python and AWS."
    warnings = detector.detect_bias(text)
    assert len(warnings) == 0
