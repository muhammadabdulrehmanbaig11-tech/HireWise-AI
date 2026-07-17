"""
ATS Resume Score Breakdown & Feedback Generator.
"""

from typing import List, Dict

class ATSScorer:
    def __init__(self):
        # Weights matching requested requirements
        self.weights = {
            'required_skills': 0.35,
            'preferred_skills': 0.10,
            'experience': 0.20,
            'semantic': 0.20,
            'education': 0.05,
            'completeness': 0.10
        }
    
    def compute_skills_score(self, jd_skills: List[str], candidate_skills: List[str]) -> float:
        if not jd_skills:
            return 100.0
        found = sum(1 for s in jd_skills if s in candidate_skills)
        return (found / len(jd_skills)) * 100
    
    def compute_experience_score(self, candidate_years: int, jd_required_years: int = 0) -> float:
        if jd_required_years == 0:
            return 100.0 if candidate_years > 0 else 50.0
        if candidate_years >= jd_required_years:
            return 100.0
        elif candidate_years >= jd_required_years * 0.5:
            return 60.0
        else:
            return 30.0
    
    def compute_education_score(self, candidate_degrees: List[str], jd_requires_degree: bool = True) -> float:
        if not jd_requires_degree:
            return 100.0
        if candidate_degrees:
            return 90.0 if len(candidate_degrees) >= 1 else 70.0
        else:
            return 30.0
    
    def compute_completeness_score(self, resume_text: str) -> float:
        score = 0.0
        if len(resume_text) > 500:
            score += 40
        elif len(resume_text) > 200:
            score += 20
        else:
            score += 5
        
        sections = ['experience', 'education', 'skills', 'projects', 'certification', 'certificate']
        text_lower = resume_text.lower()
        found = sum(1 for sec in sections if sec in text_lower)
        score += (found / len(sections)) * 60
        return min(score, 100.0)
    
    def compute_total_score(self, 
                            jd_required: List[str],
                            jd_preferred: List[str],
                            candidate_skills: List[str],
                            candidate_years: int, 
                            candidate_degrees: List[str],
                            resume_text: str,
                            semantic_score: float = 0.0,
                            jd_required_years: int = 0,
                            jd_requires_degree: bool = True) -> Dict:
        
        req_score = self.compute_skills_score(jd_required, candidate_skills)
        pref_score = self.compute_skills_score(jd_preferred, candidate_skills) if jd_preferred else 100.0
        exp_score = self.compute_experience_score(candidate_years, jd_required_years)
        edu_score = self.compute_education_score(candidate_degrees, jd_requires_degree)
        comp_score = self.compute_completeness_score(resume_text)
        
        total = (req_score * self.weights['required_skills'] +
                 pref_score * self.weights['preferred_skills'] +
                 exp_score * self.weights['experience'] +
                 semantic_score * self.weights['semantic'] +
                 edu_score * self.weights['education'] +
                 comp_score * self.weights['completeness'])
        
        return {
            'ATS_Total': round(total, 2),
            'Req_Skills_Score': round(req_score, 2),
            'Pref_Skills_Score': round(pref_score, 2),
            'Experience_Score': round(exp_score, 2),
            'Semantic_Score': round(semantic_score, 2),
            'Education_Score': round(edu_score, 2),
            'Completeness_Score': round(comp_score, 2)
        }
    
    def generate_feedback(self, jd_required: List[str], jd_preferred: List[str], candidate_skills: List[str],
                          candidate_years: int, candidate_degrees: List[str],
                          resume_text: str) -> List[str]:
        feedback = []
        
        missing_req = [s for s in jd_required if s not in candidate_skills]
        if missing_req:
            feedback.append(f"❌ Missing required skills: {', '.join(missing_req[:5])}{'...' if len(missing_req)>5 else ''}. Consider adding relevant projects or certifications.")
        else:
            feedback.append("✅ All required skills detected.")
            
        missing_pref = [s for s in jd_preferred if s not in candidate_skills]
        if missing_pref:
            feedback.append(f"ℹ️ Missing preferred skills: {', '.join(missing_pref[:3])}. Adding these can boost your rank.")
        
        if candidate_years == 0:
            feedback.append("⚠ No years of experience found. Add a clear 'Experience' section with dates and roles.")
        elif candidate_years < 2:
            feedback.append("📈 Limited experience (under 2 years). Highlight internships, academic projects, or freelance work.")
        else:
            feedback.append(f"✔ {candidate_years} years of experience detected. Quantify achievements (e.g., 'increased sales by 20%').")
        
        if not candidate_degrees:
            feedback.append("🎓 No degree information found. Add your highest degree, university, and graduation year.")
        else:
            feedback.append(f"✔ Education: {', '.join(candidate_degrees)}. Consider adding GPA if >3.0 or relevant coursework.")
        
        if len(resume_text) < 300:
            feedback.append("📄 Resume is too short (under 300 characters). Expand with detailed descriptions.")
        
        return feedback