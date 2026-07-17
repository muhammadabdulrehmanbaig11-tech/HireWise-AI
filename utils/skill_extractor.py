"""
Skill Extractor – Extract required and preferred skills from job description and resumes.
Expanded dictionary for better extraction.
"""

import re
from typing import List, Set, Dict

DEFAULT_SKILLS = {
    # Programming
    "python", "java", "javascript", "c++", "c#", "ruby", "php", "go", "rust", "typescript", "swift", "kotlin",
    # Data & DB
    "sql", "nosql", "mongodb", "postgresql", "mysql", "redis", "elasticsearch", "cassandra", "oracle", "hadoop", "spark", "kafka",
    # AI/ML
    "machine learning", "ml", "deep learning", "dl", "nlp", "computer vision", "pytorch", "tensorflow", "keras", "scikit-learn", "pandas", "numpy", "matplotlib", "seaborn", "llm", "generative ai", "transformers", "huggingface",
    # Cloud & DevOps
    "aws", "azure", "gcp", "docker", "kubernetes", "jenkins", "git", "github", "gitlab", "ci/cd", "terraform", "ansible", "linux",
    # Web & Frameworks
    "flask", "django", "fastapi", "streamlit", "react", "angular", "vue", "node.js", "express", "spring boot", "html", "css",
    # Data Viz / BI
    "tableau", "power bi", "looker", "excel", "data analysis", "data visualization",
    # Soft & Business
    "agile", "scrum", "project management", "communication", "leadership", "problem solving", "teamwork", "jira", "confluence",
    "business analysis", "sales", "marketing", "customer service"
}

# Synonyms for normalization (map variant -> canonical form)
SKILL_SYNONYMS = {
    "ml": "machine learning",
    "dl": "deep learning",
    "node": "node.js",
    "reactjs": "react",
    "vuejs": "vue",
    "golang": "go",
    "k8s": "kubernetes",
    "genai": "generative ai",
    "aws": "aws",
    "amazon web services": "aws",
    "gcp": "gcp",
    "google cloud platform": "gcp",
    "google cloud": "gcp",
}

class SkillExtractor:
    def __init__(self, skill_set: Set[str] = None):
        self.skill_set = skill_set if skill_set else DEFAULT_SKILLS
    
    def normalize_skill(self, skill: str) -> str:
        s = skill.lower().strip()
        return SKILL_SYNONYMS.get(s, s)

    def extract_skills_from_text(self, text: str) -> List[str]:
        text_lower = text.lower()
        found = []
        # Normalization
        text_lower = text_lower.replace("machine-learning", "machine learning")
        
        for skill in self.skill_set:
            pattern = r'\b' + re.escape(skill) + r'\b'
            if re.search(pattern, text_lower):
                found.append(self.normalize_skill(skill))
        
        # Unique and preserve order
        unique = []
        for s in found:
            if s not in unique:
                unique.append(s)
        return unique
    
    def extract_jd_skills(self, job_description: str) -> Dict[str, List[str]]:
        """Extract required vs preferred skills using transparent heuristics.

        The parser treats skills as required by default. It switches to
        preferred mode for section headers such as "Preferred" or for clauses
        containing phrases like "nice to have". Lines containing both required
        and preferred clauses are split so a sentence such as
        "Required Python, Preferred AWS" is handled correctly.
        """
        if not job_description or not job_description.strip():
            return {"required": [], "preferred": []}

        preferred_keywords = [
            "preferred", "nice to have", "bonus", "good to have",
            "desirable", "plus", "advantage", "optional"
        ]
        required_keywords = [
            "required", "must have", "must-have", "qualifications",
            "requirements", "essential", "need", "needs"
        ]

        required_skills: List[str] = []
        preferred_skills: List[str] = []
        current_mode = "required"

        # Split into small clauses so mixed lines classify correctly.
        clauses = []
        for line in job_description.splitlines():
            stripped = line.strip(" -•	")
            if not stripped:
                continue
            clauses.extend([c.strip(" -•	") for c in re.split(r'[.;]|,(?=\s*(?:preferred|nice to have|bonus|good to have|desirable|plus|advantage|optional|required|must))', stripped, flags=re.I) if c.strip(" -•	")])

        for clause in clauses:
            clause_lower = clause.lower()
            skills_in_clause = self.extract_skills_from_text(clause)
            has_preferred_kw = any(k in clause_lower for k in preferred_keywords)
            has_required_kw = any(k in clause_lower for k in required_keywords)

            # Section headers update mode and may not contain skills.
            if not skills_in_clause:
                if has_preferred_kw:
                    current_mode = "preferred"
                elif has_required_kw:
                    current_mode = "required"
                continue

            target = preferred_skills if (has_preferred_kw or (current_mode == "preferred" and not has_required_kw)) else required_skills
            if has_required_kw and not has_preferred_kw:
                target = required_skills

            for skill in skills_in_clause:
                if skill not in target:
                    target.append(skill)

        # Required wins if a skill appears in both buckets.
        preferred_skills = [s for s in preferred_skills if s not in required_skills]
        return {"required": required_skills, "preferred": preferred_skills}

    def extract_required_skills(self, job_description: str) -> List[str]:
        # Legacy compatibility method
        res = self.extract_jd_skills(job_description)
        return res["required"] + res["preferred"]