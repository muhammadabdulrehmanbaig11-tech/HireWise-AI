# HireWise AI - Presentation Walkthrough

## What this project does
HireWise AI is a final-project-ready HR decision-support prototype. It compares a job description with uploaded resumes, ranks candidates using an explainable ATS score, highlights skill gaps, flags potential bias indicators, generates interview questions, and exports a CSV report.

## How to run
```bash
pip install -r requirements.txt
streamlit run app.py
```

No login is required. The app opens directly to the dashboard.

## Demo files
Use the included sample files:

- `samples/sample_job_description.txt`
- `samples/sample_resume_strong.pdf`
- `samples/sample_resume_moderate.docx`
- `samples/sample_resume_weak.txt`

## 5-minute demo script
1. Open the Streamlit dashboard and introduce the responsible AI disclaimer.
2. Paste the sample job description into the Data Input section.
3. Upload the three sample resumes: strong PDF, moderate DOCX, and weak TXT.
4. Click **Screen Candidates**.
5. Show the Candidate Ranking tab and explain that ranking uses `ATS_Total` first, then match score as a tie-breaker.
6. Open Candidate Details to show the score breakdown.
7. Open Skill Gap Analysis to show missing required/preferred skills.
8. Open Bias Warnings to show how sensitive information is flagged and excluded from scoring.
9. Open Interview Questions to show generated technical, behavioral, skill-gap, and project questions.
10. Open Export Report and download the CSV.

## Limitations
- The tool is a decision-support prototype, not an automatic hiring decision system.
- Scanned/image-only PDFs are not supported because OCR is intentionally not part of the lightweight core setup.
- Bias detection is heuristic and may produce false positives or miss subtle wording.
- Optional semantic models can improve matching but are not required for the demo.
