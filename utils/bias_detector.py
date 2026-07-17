"""
Bias Detector - Scans text for potentially biased information like age, gender, marital status, nationality, etc.
"""

import re
from typing import List

class BiasDetector:
    def __init__(self):
        # Regular expressions for different types of bias
        self.bias_patterns = {
            "Age": [
                r'\b(?:age|dob|date of birth)\s*:?\s*\d{1,4}\b',
                r'\b\d{2}\s*(?:years old|yo)\b',
                r'\byoung\b'
            ],
            "Gender / Sex": [
                r'\b(?:male|female|man|woman|boy|girl)\b(?!s)',
                r'\b(?:gender|sex)\s*:?\s*(?:male|female|other)\b',
                r'\bmale only\b',
                r'\bfemale only\b'
            ],
            "Marital Status": [
                r'\b(?:married|single|divorced|widowed|marital status)\b'
            ],
            "Religion": [
                r'\b(?:religion|religious|christian|muslim|hindu|buddhist|jewish|atheist|catholic)\b'
            ],
            "Nationality / Ethnicity": [
                r'\b(?:nationality|citizenship|race|ethnicity|native speaker)\b'
            ],
            "Photo/Appearance": [
                r'\b(?:photo|headshot|picture|appearance)\b'
            ],
            "Location/Address (if unfairly used)": [
                r'\b(?:address|zip code|postal code)\b'
            ]
        }
        
    def detect_bias(self, text: str) -> List[str]:
        """Scan text and return a list of warnings about potential bias."""
        warnings = []
        text_lower = text.lower()
        
        for category, patterns in self.bias_patterns.items():
            for pattern in patterns:
                matches = re.finditer(pattern, text_lower)
                for match in matches:
                    # Avoid duplicate warnings for the same category
                    warning_msg = f"Potential {category} reference detected: '{match.group(0)}'"
                    if not any(category in w for w in warnings):
                        warnings.append(warning_msg)
                        
        return warnings
