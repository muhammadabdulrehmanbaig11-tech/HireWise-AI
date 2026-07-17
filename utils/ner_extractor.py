"""
NER Extractor for Experience, Education, Titles, Universities, Name, Email, Phone, Projects, Certifications.
Uses spaCy if available and falls back to regex when unavailable.
"""

import re
from typing import Dict, List, Tuple, Optional

# Optional spaCy support. Do not auto-download models at runtime.
try:
    import spacy  # type: ignore
    try:
        nlp = spacy.load("en_core_web_sm")
    except Exception:
        nlp = None
except Exception:
    nlp = None

class NERExtractor:
    def __init__(self):
        # Predefined lists for degree detection
        self.degrees = {
            "bachelor", "b.s", "b.sc", "b.a", "b.tech", "b.e", "b.b.a",
            "master", "m.s", "m.sc", "m.a", "m.tech", "m.e", "m.b.a",
            "phd", "doctorate", "associate", "diploma", "certification", "certificate"
        }
        # Common job titles
        self.job_titles = {
            "engineer", "developer", "scientist", "analyst", "manager", "director",
            "architect", "consultant", "specialist", "coordinator", "administrator",
            "data scientist", "machine learning engineer", "software engineer",
            "product manager", "project manager", "business analyst", "data analyst"
        }
    
    def extract_name(self, text: str) -> str:
        """Extract name (assume first PERSON entity in first few lines)."""
        if nlp:
            doc = nlp(text[:1000])
            for ent in doc.ents:
                if ent.label_ == "PERSON":
                    # Ensure it's not a common skill word or title
                    if len(ent.text.split()) >= 2:
                        return ent.text.strip()
        # Fallback to first line if it looks like a name
        first_line = text.split('\n')[0].strip()
        if 2 <= len(first_line.split()) <= 4:
            return first_line.title()
        return "Unknown"

    def extract_email(self, text: str) -> str:
        match = re.search(r'[\w\.-]+@[\w\.-]+\.\w+', text)
        return match.group(0) if match else "Unknown"

    def extract_phone(self, text: str) -> str:
        # Simplistic phone number extraction
        match = re.search(r'\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}', text)
        return match.group(0) if match else "Unknown"
        
    def extract_projects(self, text: str) -> List[str]:
        """Extract project names or phrases near the word 'Project'."""
        projects = []
        if nlp:
            doc = nlp(text)
            for i, token in enumerate(doc):
                if token.text.lower() == "project":
                    # Get a slice of text around it
                    start = max(0, i - 2)
                    end = min(len(doc), i + 4)
                    phrase = doc[start:end].text
                    projects.append(phrase.replace("\n", " ").strip())
        else:
            matches = re.findall(r'.{0,20}project.{0,30}', text, re.IGNORECASE)
            projects.extend([m.strip() for m in matches])
        return list(dict.fromkeys(projects))[:3]

    def extract_certifications(self, text: str) -> List[str]:
        """Extract certifications based on keywords."""
        certs = []
        lines = text.split('\n')
        for line in lines:
            if re.search(r'\b(certification|certificate|certified)\b', line, re.IGNORECASE):
                if len(line) < 100:
                    certs.append(line.strip())
        return list(dict.fromkeys(certs))[:3]

    def extract_experience_years(self, text: str) -> int:
        """Extract professional years of experience without treating age as experience.

        Broad matches such as "20 years" can accidentally turn sensitive age
        information into work experience. This method only accepts years when
        nearby wording clearly refers to employment or professional experience.
        """
        if not text:
            return 0

        explicit_patterns = [
            r'(\d+)\+?\s*(?:years?|yrs?)\s+of\s+(?:professional\s+)?experience',
            r'(\d+)\+?\s*(?:years?|yrs?)\s+(?:professional\s+)?experience',
            r'(?:experience|experienced)\s+(?:of|with|in)?\s*(\d+)\+?\s*(?:years?|yrs?)',
            r'(?:worked|working)\s+(?:for\s+)?(\d+)\+?\s*(?:years?|yrs?)',
            r'(?:over|more than|at least)\s+(\d+)\+?\s*(?:years?|yrs?)\s+(?:of\s+)?experience',
        ]
        values = []
        for pattern in explicit_patterns:
            values.extend(
                int(m) for m in re.findall(pattern, text, re.IGNORECASE)
                if int(m) < 50
            )

        blocked_terms = {"age", "years old", "dob", "date of birth", "born", "marital"}
        context_terms = {
            "experience", "worked", "working", "developer", "engineer", "analyst",
            "scientist", "manager", "consultant", "employment", "professional",
            "career", "role", "roles"
        }
        for line in text.splitlines():
            lower = line.lower()
            if any(term in lower for term in blocked_terms):
                continue
            if not any(term in lower for term in context_terms):
                continue
            values.extend(
                int(m) for m in re.findall(r'(\d+)\+?\s*(?:years?|yrs?)', lower)
                if int(m) < 50
            )

        return max(values) if values else 0

    def extract_degrees(self, text: str) -> List[str]:
        text_lower = text.lower()
        found = []
        for deg in self.degrees:
            pattern = r'\b' + re.escape(deg) + r'\b'
            if re.search(pattern, text_lower):
                found.append(deg.title())
        return list(dict.fromkeys(found))
    
    def extract_universities(self, text: str) -> List[str]:
        universities = set()
        if nlp:
            doc = nlp(text[:10000])
            for ent in doc.ents:
                if ent.label_ == "ORG":
                    ent_text = ent.text.lower()
                    if any(keyword in ent_text for keyword in ["university", "college", "institute", "school"]):
                        universities.add(ent.text.strip())
        patterns = [
            r'([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\s+University',
            r'University\s+of\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)',
        ]
        for pattern in patterns:
            matches = re.findall(pattern, text)
            for m in matches:
                if isinstance(m, str):
                    universities.add(m.strip() + " University" if "University" not in m else m.strip())
        return list(universities)[:3]
    
    def extract_job_titles(self, text: str) -> List[str]:
        title_patterns = [
            r'(?:experience as|worked as|position as|role as|job title)\s+([A-Za-z\s]+?)(?:\.|,|\n|$)',
            r'(?:Current|Previous)\s+([A-Za-z\s]+?)(?:\s+at|\s+for|\s+with|\.|\n)'
        ]
        found_titles = set()
        for pattern in title_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            for m in matches:
                cleaned = m.strip().title()
                if len(cleaned) > 2 and len(cleaned.split()) <= 4:
                    found_titles.add(cleaned)
        
        for title in self.job_titles:
            if re.search(r'\b' + re.escape(title) + r'\b', text.lower()):
                found_titles.add(title.title())
        
        return list(found_titles)[:3]
    
    def extract_all(self, text: str) -> Dict:
        return {
            'name': self.extract_name(text),
            'email': self.extract_email(text),
            'phone': self.extract_phone(text),
            'years_experience': self.extract_experience_years(text),
            'degrees': self.extract_degrees(text),
            'universities': self.extract_universities(text),
            'job_titles': self.extract_job_titles(text),
            'projects': self.extract_projects(text),
            'certifications': self.extract_certifications(text)
        }