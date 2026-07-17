# HireWise AI

**Resume Screening and Skill Gap Analysis System**

HireWise AI is a **final-project-ready, demo-ready HR decision-support prototype**. It features a modern, clean Streamlit dashboard that helps a recruiter upload resumes, paste a job description, extract candidate skills, compare candidates with required/preferred skills, rank candidates with an explainable ATS-style score, flag potential bias indicators, generate interview questions, and export a CSV report.

> **Responsible AI disclaimer:** HireWise AI is an HR decision-support prototype. It does not make final hiring decisions. Scores are based on extracted resume and job description information and must be reviewed by a human recruiter. The system attempts to reduce bias by excluding sensitive personal information from scoring where possible, but it cannot guarantee complete fairness.

---

## Features that work in the core Streamlit app

- **No login required** - the app opens directly to the dashboard for seamless presentation.
- Job description text input.
- Multi-resume upload for `.pdf`, `.docx`, and `.txt` files.
- Resume text extraction using PyPDF2/pdfplumber and python-docx.
- Offline-safe text preprocessing with regex fallback; spaCy is optional.
- Required/preferred skill extraction from job descriptions.
- Candidate skill extraction from resumes.
- TF-IDF candidate matching.
- Optional semantic/hybrid matching if optional libraries are installed.
- Explainable ATS score:
  - Required skills: 35%
  - Preferred skills: 10%
  - Experience: 20%
  - Semantic/matching score: 20%
  - Education/certification relevance: 5%
  - Resume completeness: 10%
- Ranking by final `ATS_Total`, not only similarity score.
- Candidate categories:
  - 80–100: Strong Match / Recommended for interview
  - 60–79: Moderate Match / Review manually
  - Below 60: Weak Match / Low priority
- Bias-warning panel for age, gendered wording, marital status, religion, nationality/ethnicity, photo/appearance, and address/location signals.
- Rule-based interview question generation that works without OpenAI.
- CSV export with the required columns.
- Sample demo files included.
- Unit tests included.
- Optional FastAPI backend for API experimentation.

---

## Project structure

```text
HireWise-AI/
├── app.py
├── main.py                         # optional FastAPI backend
├── config.yaml
├── requirements.txt                # core Streamlit app dependencies
├── requirements-optional.txt       # optional advanced dependencies
├── Dockerfile
├── README.md
├── FINAL_AUDIT_REPORT.md
├── samples/
│   ├── sample_job_description.txt
│   ├── sample_resume_strong.pdf
│   ├── sample_resume_strong.txt
│   ├── sample_resume_moderate.docx
│   ├── sample_resume_moderate.txt
│   └── sample_resume_weak.txt
├── models/
├── utils/
└── tests/
```

---

## Setup on Windows

```powershell
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

## Setup on Mac/Linux

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

---

## Optional advanced dependencies

The core app works without spaCy, OpenAI, MLflow, FastAPI, torch, sentence-transformers, or FAISS.

To experiment with optional features:

```bash
pip install -r requirements-optional.txt
```

Optional spaCy model:

```bash
python -m spacy download en_core_web_sm
```

OpenAI interview-question generation is optional. If `OPENAI_API_KEY` is blank or unavailable, the rule-based question generator is used automatically.

---

## Optional FastAPI backend

FastAPI is optional. Install optional requirements first:

```bash
pip install -r requirements-optional.txt
uvicorn main:app --reload --port 8000
```

Then open:

```text
http://127.0.0.1:8000/docs
```

Tested endpoints include:

- `GET /health`
- `POST /parse-job`
- `POST /parse-resume`
- `POST /generate-questions`

---

## Run tests

Core test run after installing only `requirements.txt`:

```bash
pytest tests/ -v
```

If optional FastAPI is not installed, the FastAPI tests skip safely.

---

## Recommended demo workflow

1. Start the app with `streamlit run app.py`.
2. The app will open directly to the dashboard.
3. In the **Data Input** section, paste `samples/sample_job_description.txt` into the job description field.
4. Upload:
   - `samples/sample_resume_strong.pdf`
   - `samples/sample_resume_moderate.docx`
   - `samples/sample_resume_weak.txt`
5. Click **Screen Candidates**.
6. Show the **Candidate Ranking** tab.
7. Open the **Candidate Details** tab for an in-depth score breakdown.
8. Open **Skill Gap Analysis**.
9. Open **Bias Warnings**.
10. Open **Interview Questions**.
11. Go to the **Export Report** tab and download the CSV.

Expected sample outcome:

- Strong PDF candidate: strong match.
- Moderate DOCX candidate: moderate match.
- Weak TXT candidate: weak match and bias warnings.

---

## Streamlit Community Cloud Deployment

1. Push this project to your GitHub repository.
2. Go to [Streamlit Community Cloud](https://streamlit.io/cloud) and log in.
3. Click **New app**.
4. Configure the deployment:
   - **Repository:** `muhammadabdulrehmanbaig11-tech/HireWise-AI`
   - **Branch:** `main`
   - **Main file path:** `app.py`
5. Click **Deploy**.

---

## CSV export columns

The exported CSV contains exactly:

```text
Name, Email, Score, Category, Matched Skills, Missing Required Skills,
Missing Preferred Skills, Experience Match, Bias Warnings, Recommendation
```

---

## Limitations

- This is a final-project-ready prototype, not enterprise HR software.
- It does not replace human recruiter judgement.
- Regex-based skill and bias extraction can produce false positives or miss subtle cases.
- Resume parsing may struggle with scanned PDFs, image-only PDFs, or highly designed multi-column resumes.
- Semantic/BERT matching requires optional heavy dependencies and model downloads.
- No persistent database is included; results live in the Streamlit session.
- No encryption, audit log, role-management, or compliance workflow is implemented.

---

## Future improvements

- Add OCR for scanned/image-based resumes.
- Add database persistence.
- Add recruiter/user roles.
- Add audit logging and anonymized review mode.
- Add deeper fairness evaluation and validation.
- Add a polished PDF report export after sanitising special characters.
