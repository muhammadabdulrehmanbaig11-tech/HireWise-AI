"""
Text preprocessing utilities for HireWise AI.

The core app intentionally avoids runtime downloads. spaCy is optional: if it or
its English model is unavailable, the preprocessor falls back to regex-based
text processing so the demo remains reliable offline.
"""

import re
from typing import List, Tuple

from utils.logger import setup_logger
from utils.ner_extractor import NERExtractor
from utils.skill_extractor import SkillExtractor, DEFAULT_SKILLS

logger = setup_logger(__name__)

try:  # Optional spaCy support
    import spacy  # type: ignore
    try:
        nlp = spacy.load("en_core_web_sm")
    except Exception:
        nlp = None
except Exception:
    nlp = None

USE_SPACY = nlp is not None

BASIC_STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from", "has",
    "have", "he", "in", "is", "it", "its", "of", "on", "or", "she", "that",
    "the", "their", "this", "to", "with", "we", "you", "your", "our", "they",
    "experience", "year", "years", "skill", "skills", "work", "job", "role",
    "company", "candidate", "resume", "cv", "applicant", "position"
}


def _regex_word_tokenize(text: str) -> List[str]:
    return re.findall(r"\b[a-zA-Z][a-zA-Z0-9+#.\-/]*\b", text.lower())


class TextPreprocessor:
    def __init__(self, skill_set: set = None):
        self.stop_words = set(BASIC_STOPWORDS)
        self.skill_extractor = SkillExtractor(skill_set or DEFAULT_SKILLS)
        self.skill_set = skill_set if skill_set else DEFAULT_SKILLS
        self.ner = NERExtractor()

    def clean_text(self, text: str) -> str:
        """Basic cleaning while preserving tokens such as c++, c#, node.js, ci/cd."""
        text = text.lower()
        text = text.replace("machine-learning", "machine learning")
        text = re.sub(r"[^a-zA-Z0-9+#./\-\s]", " ", text)
        text = re.sub(r"\s+", " ", text).strip()
        return text

    def tokenize(self, text: str) -> List[str]:
        """Tokenize text. Uses spaCy if available, otherwise a deterministic regex fallback."""
        if USE_SPACY:
            doc = nlp(text)  # type: ignore[misc]
            return [token.text.lower() for token in doc if not token.is_punct and not token.is_space]
        return _regex_word_tokenize(text)

    def remove_stopwords(self, tokens: List[str]) -> List[str]:
        return [t for t in tokens if t not in self.stop_words]

    def lemmatize(self, tokens: List[str]) -> List[str]:
        """Lightweight fallback lemmatization.

        This avoids requiring NLTK WordNet data at runtime. It only normalizes a
        few common plural forms and leaves technical tokens untouched.
        """
        normalized = []
        for token in tokens:
            if len(token) > 4 and token.endswith("ies"):
                normalized.append(token[:-3] + "y")
            elif len(token) > 4 and token.endswith("s") and not token.endswith(("ss", "us", "js")):
                normalized.append(token[:-1])
            else:
                normalized.append(token)
        return normalized

    def extract_skills(self, text: str) -> List[str]:
        return self.skill_extractor.extract_skills_from_text(text)

    def extract_ner_info(self, raw_text: str) -> dict:
        try:
            return self.ner.extract_all(raw_text)
        except Exception as e:
            logger.warning(f"NER extraction failed: {str(e)}")
            return {}

    def preprocess(self, raw_text: str) -> Tuple[str, List[str], List[str]]:
        if not raw_text or not isinstance(raw_text, str):
            return "", [], []

        cleaned = self.clean_text(raw_text)
        tokens = self.tokenize(cleaned)
        tokens_no_stop = self.remove_stopwords(tokens)
        tokens_lemmatized = self.lemmatize(tokens_no_stop)
        skills = self.extract_skills(raw_text)
        cleaned_string = " ".join(tokens_lemmatized)
        return cleaned_string, tokens_lemmatized, skills


if __name__ == "__main__":
    sample_text = "John Doe is a Python Developer with 5 years in Machine Learning, SQL, and Docker."
    preprocessor = TextPreprocessor()
    cleaned, tokens, skills = preprocessor.preprocess(sample_text)
    print("Cleaned string:", cleaned[:200], "...")
    print("Skills found:", skills)
