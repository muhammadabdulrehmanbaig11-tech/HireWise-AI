from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Optional
import tempfile
import os

from models.resume_parser import ResumeParser
from models.text_preprocessor import TextPreprocessor
from utils.skill_extractor import SkillExtractor
from utils.ats_scorer import ATSScorer
from utils.bias_detector import BiasDetector
from utils.question_generator import InterviewQuestionGenerator

app = FastAPI(title="HireWise AI API")

parser = ResumeParser()
preprocessor = TextPreprocessor()
skill_extractor = SkillExtractor()
ats_scorer = ATSScorer()
bias_detector = BiasDetector()
question_generator = InterviewQuestionGenerator()

class JobDescriptionReq(BaseModel):
    text: str

@app.get("/health")
def health_check():
    return {"status": "ok", "service": "HireWise AI API"}

@app.post("/parse-job")
def parse_job(jd: JobDescriptionReq):
    if not jd.text.strip():
        raise HTTPException(status_code=400, detail="Job description text is empty")
    skills = skill_extractor.extract_jd_skills(jd.text)
    return {"status": "success", "required_skills": skills["required"], "preferred_skills": skills["preferred"]}

@app.post("/parse-resume")
async def parse_resume(file: UploadFile = File(...)):
    with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(file.filename)[1]) as tmp:
        tmp.write(await file.read())
        tmp_path = tmp.name

    try:
        raw_text, error = parser.parse(tmp_path)
        if not raw_text:
            raise HTTPException(status_code=400, detail=error or "Failed to parse resume")
        
        cleaned, tokens, skills = preprocessor.preprocess(raw_text)
        ner_info = preprocessor.extract_ner_info(raw_text)
        bias_warnings = bias_detector.detect_bias(raw_text)
        
        return {
            "status": "success",
            "filename": file.filename,
            "skills_detected": skills,
            "ner_info": ner_info,
            "bias_warnings": bias_warnings
        }
    finally:
        os.unlink(tmp_path)

@app.post("/generate-questions")
def generate_questions(matched_skills: List[str], missing_skills: List[str], projects: List[str]):
    questions = question_generator.generate(matched_skills, missing_skills, projects)
    return {"status": "success", "questions": questions}
