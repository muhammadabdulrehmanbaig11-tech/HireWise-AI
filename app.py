import streamlit as st
import pandas as pd
import os
import tempfile
import matplotlib.pyplot as plt
import yaml
import plotly.graph_objects as go
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Load config
try:
    with open("config.yaml", "r") as f:
        config = yaml.safe_load(f)
except Exception:
    config = {"app": {"title": "HireWise AI"}, "matching": {"top_k_default": 10}}

# Import our modules
from models.resume_parser import ResumeParser
from models.text_preprocessor import TextPreprocessor
from models.matcher import BaselineMatcher
from models.semantic_matcher import SemanticMatcher
from models.hybrid_matcher import HybridMatcher
from utils.resume_summarizer import ResumeSummarizer
from utils.skill_extractor import SkillExtractor
from utils.ats_scorer import ATSScorer
from utils.skill_gap_analyzer import SkillGapAnalyzer
from utils.evaluator import evaluate_matcher
from utils.bias_detector import BiasDetector
from utils.question_generator import InterviewQuestionGenerator
from utils.export_utils import match_category, build_export_dataframe

# Optional MLflow
try:
    import mlflow
    MLFLOW_AVAILABLE = config.get("app", {}).get("enable_mlflow", False)
except ImportError:
    MLFLOW_AVAILABLE = False

# ============================================================================
# PAGE CONFIG & CUSTOM CSS
# ============================================================================
st.set_page_config(
    page_title=config.get("app", {}).get("title", "HireWise AI"),
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    .main .block-container { padding-top: 1.5rem; padding-bottom: 2rem; }
    .custom-header {
        background: linear-gradient(90deg, #1A237E, #0D47A1);
        padding: 1.5rem; border-radius: 12px; margin-bottom: 1.5rem; text-align: center; box-shadow: 0 4px 10px rgba(0,0,0,0.15);
    }
    .custom-header h1 { color: #FFFFFF; margin: 0; font-size: 2.2rem; font-weight: 700; }
    .custom-header h3 { color: #E3F2FD; margin: 0.2rem 0 0.5rem 0; font-size: 1.2rem; font-weight: 400; }
    .custom-header p { color: #BBDEFB; margin: 0; font-size: 0.95rem; }
    .metric-card {
        background-color: #F8F9FA; border-left: 5px solid #0D47A1; border-radius: 8px; padding: 1.2rem; margin-bottom: 1rem; box-shadow: 0 2px 5px rgba(0,0,0,0.05); color: #212529;
    }
    .metric-card h3 { margin-top: 0; font-size: 1.1rem; color: #495057; }
    .metric-card h2 { margin: 0; font-size: 1.8rem; color: #0D47A1; font-weight: 700; }
    
    /* Dark mode adjustments for metric cards if user is on dark theme */
    @media (prefers-color-scheme: dark) {
        .metric-card { background-color: #262730; border-left: 5px solid #64B5F6; color: #E0E0E0; }
        .metric-card h3 { color: #B0BEC5; }
        .metric-card h2 { color: #64B5F6; }
    }
    
    .stButton > button { background-color: #0D47A1; color: white; border-radius: 8px; font-weight: 600; border: none; padding: 0.5rem 1rem; transition: all 0.3s ease; }
    .stButton > button:hover { background-color: #1565C0; transform: translateY(-2px); box-shadow: 0 4px 8px rgba(0,0,0,0.1); }
    .stTabs [data-baseweb="tab-list"] { gap: 8px; }
    .stTabs [data-baseweb="tab"] { border-radius: 8px 8px 0 0; padding: 10px 16px; font-weight: 600; }
    .stTabs [aria-selected="true"] { background-color: #0D47A1; color: white !important; }
    .disclaimer { font-size: 0.85rem; color: #666; font-style: italic; background-color: #FFF3CD; padding: 12px; border-radius: 8px; margin-top: 10px; border-left: 4px solid #FFC107; color: #856404; }
    @media (prefers-color-scheme: dark) {
        .disclaimer { background-color: #332B00; color: #FFD54F; border-left: 4px solid #FFC107; }
    }
</style>
""", unsafe_allow_html=True)

# ============================================================================
# INIT SESSION STATE
# ============================================================================
if 'screening_results' not in st.session_state:
    st.session_state.screening_results = None
if 'jd_required_skills' not in st.session_state:
    st.session_state.jd_required_skills = []
if 'jd_preferred_skills' not in st.session_state:
    st.session_state.jd_preferred_skills = []

# ============================================================================
# HEADER & SIDEBAR
# ============================================================================
st.markdown('''
<div class="custom-header">
    <h1>🚀 HireWise AI</h1>
    <h3>Resume Screening and Skill Gap Analysis System</h3>
    <p>Explainable candidate ranking for responsible hiring decisions.</p>
</div>
''', unsafe_allow_html=True)

st.markdown('<div class="disclaimer"><b>Responsible AI Disclaimer:</b> HireWise AI is an HR decision-support prototype. It does not make final hiring decisions. All results must be reviewed by a human recruiter.</div>', unsafe_allow_html=True)
st.write("")

with st.sidebar:
    st.markdown("## 📊 Workflow Guide")
    st.markdown("""
    1. **Data Input**: Paste Job Description and upload Resumes.
    2. **Screening**: Click 'Screen Candidates'.
    3. **Review**: Check the tabs for Rankings, Skill Gaps, and Bias Warnings.
    4. **Export**: Download the CSV report.
    """)
    st.markdown("---")
    st.markdown("### ⚙️ Supported Formats")
    st.markdown("`PDF`, `DOCX`, `TXT`")
    st.markdown("---")
    st.markdown("### 💡 Notes")
    st.info("Advanced semantic models (BERT) are optional. The system seamlessly falls back to TF-IDF if they are uninstalled.")

# ============================================================================
# DATA INPUT SECTION
# ============================================================================
st.markdown("### 📥 Data Input")

input_container = st.container()
with input_container:
    col_left, col_right = st.columns([1, 1], gap="large")
    with col_left:
        st.markdown("**1. Upload Resumes**")
        uploaded_files = st.file_uploader(
            "Upload multiple PDF, DOCX, or TXT resumes",
            type=['pdf', 'docx', 'txt'],
            accept_multiple_files=True,
            label_visibility="collapsed"
        )
        st.caption("Sample files provided in `samples/` directory.")
        
    with col_right:
        st.markdown("**2. Job Description**")
        jd_text = st.text_area(
            "Paste the job description here",
            height=150,
            placeholder="e.g., We are looking for a Python developer with required experience in Machine Learning. Preferred skills include AWS and Docker.",
            label_visibility="collapsed"
        )
        
    st.markdown("**3. Configuration & Execution**")
    config_col, btn_col = st.columns([2, 1])
    with config_col:
        matcher_type = st.selectbox(
            "Matching Engine",
            options=["Baseline (TF-IDF)", "Semantic (BERT+FAISS)", "Hybrid (TF-IDF + BERT)"],
            index=2
        )
    with btn_col:
        st.write("")
        st.write("")
        process_btn = st.button("🚀 Screen Candidates", type="primary", use_container_width=True)

# ============================================================================
# MAIN PROCESSING
# ============================================================================
if process_btn:
    if not uploaded_files:
        st.error("❌ Please upload at least one resume file.")
    elif not jd_text.strip():
        st.error("❌ Please enter a job description.")
    else:
        with st.spinner("⏳ Parsing job description and resumes..."):
            parser = ResumeParser()
            preprocessor = TextPreprocessor()
            summarizer = ResumeSummarizer()
            skill_extractor = SkillExtractor()
            ats_scorer = ATSScorer()
            bias_detector = BiasDetector()
            question_generator = InterviewQuestionGenerator()
            
            jd_skills_dict = skill_extractor.extract_jd_skills(jd_text)
            st.session_state.jd_required_skills = jd_skills_dict["required"]
            st.session_state.jd_preferred_skills = jd_skills_dict["preferred"]
            
            resume_texts_cleaned = []
            resume_names = []
            resume_skills = []
            resume_ner = []
            resume_summaries = []
            ats_scores_list = []
            bias_warnings_list = []
            questions_list = []
            
            progress_bar = st.progress(0)
            for idx, uploaded_file in enumerate(uploaded_files):
                with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(uploaded_file.name)[1]) as tmp_file:
                    tmp_file.write(uploaded_file.getvalue())
                    tmp_path = tmp_file.name
                
                raw_text, error = parser.parse(tmp_path)
                if raw_text:
                    cleaned, tokens, skills = preprocessor.preprocess(raw_text)
                    ner_info = preprocessor.extract_ner_info(raw_text)
                    summary = summarizer.generate_summary(ner_info, skills, uploaded_file.name)
                    
                    # Bias detection
                    bias_warnings = bias_detector.detect_bias(raw_text)
                    bias_warnings_list.append(bias_warnings)
                    
                    # ATS Score (semantic will be updated later)
                    ats_result = ats_scorer.compute_total_score(
                        jd_required=st.session_state.jd_required_skills,
                        jd_preferred=st.session_state.jd_preferred_skills,
                        candidate_skills=skills,
                        candidate_years=ner_info.get('years_experience', 0),
                        candidate_degrees=ner_info.get('degrees', []),
                        resume_text=raw_text,
                        semantic_score=0.0  # Placeholder, will update after matching
                    )
                    
                    # Questions
                    matched_req = [s for s in st.session_state.jd_required_skills if s in skills]
                    missing_req = [s for s in st.session_state.jd_required_skills if s not in skills]
                    projects = ner_info.get('projects', [])
                    questions = question_generator.generate(matched_req, missing_req, projects)
                    questions_list.append(questions)
                    
                    ats_scores_list.append(ats_result)
                    resume_summaries.append(summary)
                    resume_texts_cleaned.append(cleaned)
                    resume_names.append(uploaded_file.name)
                    resume_skills.append(skills)
                    resume_ner.append(ner_info)
                else:
                    st.warning(f"⚠️ Could not parse {uploaded_file.name}: {error}")
                
                os.unlink(tmp_path)
                progress_bar.progress((idx + 1) / len(uploaded_files))
            
            if not resume_texts_cleaned:
                st.error("No valid resumes could be processed. Check file formats.")
                st.stop()
            
            # Matching
            with st.spinner(f"⏳ Running {matcher_type}..."):
                hybrid_alpha = 0.4
                try:
                    if matcher_type == "Baseline (TF-IDF)":
                        matcher = BaselineMatcher()
                        results_df = matcher.rank_resumes(resume_texts_cleaned, resume_names, jd_text)
                        if 'Match_Score' not in results_df.columns:
                            results_df['Match_Score'] = results_df['TFIDF_Score']
                    elif matcher_type == "Semantic (BERT+FAISS)":
                        matcher = SemanticMatcher(use_faiss=True)
                        matcher.fit_resumes(resume_texts_cleaned, resume_names)
                        results_df = matcher.rank_resumes(jd_text, top_k=None)
                    else:
                        matcher = HybridMatcher(alpha=hybrid_alpha, use_faiss=True)
                        matcher.fit_resumes(resume_texts_cleaned, resume_names)
                        results_df = matcher.rank_resumes(jd_text, top_k=None)
                        results_df['Match_Score'] = results_df['Hybrid_Score']
                except ImportError as e:
                    st.warning("⚠️ Semantic model unavailable; using TF-IDF fallback. Please install sentence-transformers.")
                    matcher_type = "Baseline (TF-IDF)"
                    matcher = BaselineMatcher()
                    results_df = matcher.rank_resumes(resume_texts_cleaned, resume_names, jd_text)
                    if 'Match_Score' not in results_df.columns:
                        results_df['Match_Score'] = results_df['TFIDF_Score']
                except Exception as e:
                    st.warning(f"⚠️ Error with {matcher_type}: {e}. Falling back to TF-IDF.")
                    matcher_type = "Baseline (TF-IDF)"
                    matcher = BaselineMatcher()
                    results_df = matcher.rank_resumes(resume_texts_cleaned, resume_names, jd_text)
                    if 'Match_Score' not in results_df.columns:
                        results_df['Match_Score'] = results_df['TFIDF_Score']
            
            # Update ATS scores with semantic score if available
            for idx, row in results_df.iterrows():
                fname = row['Filename']
                orig_idx = resume_names.index(fname)
                semantic_val = row.get('BERT_Score', row.get('Match_Score', 0))
                
                ats_result = ats_scorer.compute_total_score(
                    jd_required=st.session_state.jd_required_skills,
                    jd_preferred=st.session_state.jd_preferred_skills,
                    candidate_skills=resume_skills[orig_idx],
                    candidate_years=resume_ner[orig_idx].get('years_experience', 0),
                    candidate_degrees=resume_ner[orig_idx].get('degrees', []),
                    resume_text=resume_texts_cleaned[orig_idx],
                    semantic_score=semantic_val
                )
                ats_scores_list[orig_idx] = ats_result

            # Attach ATS scores to the matched rows and rank by final ATS score.
            ats_by_filename = {resume_names[i]: ats_scores_list[i] for i in range(len(resume_names))}
            for score_col in [
                'ATS_Total', 'Req_Skills_Score', 'Pref_Skills_Score',
                'Experience_Score', 'Semantic_Score', 'Education_Score', 'Completeness_Score'
            ]:
                results_df[score_col] = results_df['Filename'].map(
                    lambda f, c=score_col: ats_by_filename.get(f, {}).get(c, 0.0)
                )
            
            # Sort by ATS_Total first, Match_Score second
            results_df = results_df.sort_values(
                ['ATS_Total', 'Match_Score'], ascending=[False, False]
            ).reset_index(drop=True)
            results_df['Rank'] = range(1, len(results_df) + 1)

            # MLflow Tracking
            if MLFLOW_AVAILABLE:
                try:
                    mlflow.set_experiment("HireWise_Screening")
                    with mlflow.start_run():
                        mlflow.log_param("matcher_type", matcher_type)
                        mlflow.log_param("candidate_count", len(resume_names))
                        mlflow.log_metric("avg_match_score", results_df['Match_Score'].mean())
                        mlflow.log_metric("avg_ats_score", results_df['ATS_Total'].mean())
                except Exception as e:
                    st.warning(f"MLflow tracking skipped: {e}")
            
            st.session_state.screening_results = results_df
            st.session_state.resume_skills_map = {name: skills for name, skills in zip(resume_names, resume_skills)}
            st.session_state.resume_ner_map = {name: ner for name, ner in zip(resume_names, resume_ner)}
            st.session_state.resume_summaries = resume_summaries
            st.session_state.ats_scores = ats_scores_list
            st.session_state.bias_warnings_map = {name: bw for name, bw in zip(resume_names, bias_warnings_list)}
            st.session_state.questions_map = {name: q for name, q in zip(resume_names, questions_list)}
            st.session_state.last_jd_text = jd_text
            st.session_state.last_matcher_type = matcher_type
            
            st.rerun()

# ============================================================================
# RESULTS TABS
# ============================================================================
if st.session_state.screening_results is not None:
    st.markdown("---")
    st.markdown("### 📈 Analysis Results")
    
    results_df = st.session_state.screening_results
    resume_skills_map = st.session_state.resume_skills_map
    resume_ner_map = st.session_state.resume_ner_map
    ats_scores = st.session_state.ats_scores
    bias_warnings_map = st.session_state.bias_warnings_map
    questions_map = st.session_state.questions_map
    matcher_type = st.session_state.last_matcher_type
    jd_text = st.session_state.last_jd_text
    
    top_k = config.get('matching', {}).get('top_k_default', 10)
    results_df_display = results_df.head(top_k).copy()
    
    # Enrich DF for display
    results_df_display['Name'] = results_df_display['Filename'].map(lambda f: resume_ner_map[f].get('name', 'Unknown'))
    results_df_display['Email'] = results_df_display['Filename'].map(lambda f: resume_ner_map[f].get('email', 'Unknown'))
    results_df_display['Phone'] = results_df_display['Filename'].map(lambda f: resume_ner_map[f].get('phone', 'Unknown'))
    results_df_display['Exp(yrs)'] = results_df_display['Filename'].map(lambda f: resume_ner_map[f].get('years_experience', 0))
    results_df_display['Bias Warnings'] = results_df_display['Filename'].map(lambda f: "⚠️ Yes" if bias_warnings_map[f] else "✅ No")
    
    results_df_display['Category'] = results_df_display['ATS_Total'].apply(match_category)
    results_df_display['Recommendation'] = results_df_display['Category']
    
    results_df_display['Matched Skills'] = results_df_display['Filename'].map(
        lambda f: ", ".join([s for s in st.session_state.jd_required_skills + st.session_state.jd_preferred_skills if s in resume_skills_map.get(f, [])])
    )
    results_df_display['Missing Required Skills'] = results_df_display['Filename'].map(
        lambda f: ", ".join([s for s in st.session_state.jd_required_skills if s not in resume_skills_map.get(f, [])])
    )
    results_df_display['Missing Preferred Skills'] = results_df_display['Filename'].map(
        lambda f: ", ".join([s for s in st.session_state.jd_preferred_skills if s not in resume_skills_map.get(f, [])])
    )
    results_df_display['Bias Warning Details'] = results_df_display['Filename'].map(
        lambda f: " | ".join(bias_warnings_map.get(f, []))
    )

    # 1. METRICS
    m1, m2, m3, m4 = st.columns(4)
    with m1:
        st.markdown('<div class="metric-card"><h3>Total Candidates</h3><h2>{}</h2></div>'.format(len(results_df)), unsafe_allow_html=True)
    with m2:
        avg_score = results_df['ATS_Total'].mean() if len(results_df) > 0 else 0
        st.markdown('<div class="metric-card"><h3>Avg ATS Score</h3><h2>{:.1f} / 100</h2></div>'.format(avg_score), unsafe_allow_html=True)
    with m3:
        strong_count = sum(results_df_display['Category'].str.contains('Strong'))
        st.markdown('<div class="metric-card"><h3>Strong Matches</h3><h2>{}</h2></div>'.format(strong_count), unsafe_allow_html=True)
    with m4:
        # Find most common missing skill
        all_missing = []
        for f in results_df_display['Filename']:
            all_missing.extend([s for s in st.session_state.jd_required_skills if s not in resume_skills_map.get(f, [])])
        if all_missing:
            most_common = max(set(all_missing), key=all_missing.count)
        else:
            most_common = "None"
        st.markdown('<div class="metric-card"><h3>Common Missing Skill</h3><h2>{}</h2></div>'.format(most_common.title()), unsafe_allow_html=True)

    # 2. TABS
    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
        "🏆 Candidate Ranking", 
        "👤 Candidate Details", 
        "💡 Skill Gap Analysis", 
        "⚠️ Bias Warnings", 
        "🎙️ Interview Questions", 
        "📥 Export Report"
    ])
    
    with tab1:
        st.markdown("#### Candidate Ranking Table")
        st.info("Ranked by Total ATS Score (Match Score used as tie-breaker).")
        
        # Style formatting for the dataframe
        def highlight_category(val):
            if "Strong" in str(val):
                return 'color: #155724; background-color: #d4edda; font-weight: bold'
            elif "Moderate" in str(val):
                return 'color: #856404; background-color: #fff3cd; font-weight: bold'
            elif "Weak" in str(val):
                return 'color: #721c24; background-color: #f8d7da; font-weight: bold'
            return ''
            
        display_cols = ['Rank', 'Name', 'ATS_Total', 'Category', 'Match_Score', 'Exp(yrs)', 'Recommendation']
        
        def style_candidate_table(df):
            styler = df.style
            try:
                return styler.map(highlight_category, subset=['Category', 'Recommendation']).format({'ATS_Total': "{:.1f}", 'Match_Score': "{:.2f}"})
            except AttributeError:
                return styler.applymap(highlight_category, subset=['Category', 'Recommendation']).format({'ATS_Total': "{:.1f}", 'Match_Score': "{:.2f}"})

        try:
            df_styled = style_candidate_table(results_df_display[display_cols])
            st.dataframe(df_styled, use_container_width=True, hide_index=True)
        except Exception as e:
            st.warning("Table styling could not be applied, showing plain results table.")
            st.dataframe(results_df_display[display_cols], use_container_width=True, hide_index=True)

    with tab2:
        st.markdown("#### Detailed Candidate Analysis")
        if len(results_df_display) > 0:
            candidate_names = results_df_display['Name'].tolist()
            selected_name = st.selectbox("Select a Candidate:", candidate_names)
            
            cand_row = results_df_display[results_df_display['Name'] == selected_name].iloc[0]
            filename = cand_row['Filename']
            ner_info = resume_ner_map.get(filename, {})
            
            st.markdown(f"### {selected_name}")
            c1, c2 = st.columns([2, 1])
            with c1:
                st.markdown(f"**Email:** {cand_row['Email']} | **Phone:** {cand_row['Phone']}")
                st.markdown(f"**Education:** {', '.join(ner_info.get('degrees', []))}")
                st.markdown(f"**Top Match Category:** {cand_row['Category']}")
            with c2:
                st.metric("Total ATS Score", f"{cand_row['ATS_Total']:.1f} / 100")
            
            st.markdown("##### Score Breakdown")
            sc1, sc2, sc3, sc4, sc5, sc6 = st.columns(6)
            sc1.metric("Required Skills", f"{cand_row.get('Req_Skills_Score', 0):.1f}")
            sc2.metric("Preferred Skills", f"{cand_row.get('Pref_Skills_Score', 0):.1f}")
            sc3.metric("Experience", f"{cand_row.get('Experience_Score', 0):.1f}")
            sc4.metric("Semantic", f"{cand_row.get('Semantic_Score', 0):.1f}")
            sc5.metric("Education", f"{cand_row.get('Education_Score', 0):.1f}")
            sc6.metric("Completeness", f"{cand_row.get('Completeness_Score', 0):.1f}")
            
    with tab3:
        st.markdown("#### Skill Gap Analysis")
        c_req, c_pref = st.columns(2)
        with c_req:
            st.success(f"**📌 Required by JD:** {', '.join(st.session_state.jd_required_skills) if st.session_state.jd_required_skills else 'None'}")
        with c_pref:
            st.info(f"**🌟 Preferred by JD:** {', '.join(st.session_state.jd_preferred_skills) if st.session_state.jd_preferred_skills else 'None'}")
            
        st.markdown("---")
        for idx, row in results_df_display.iterrows():
            with st.expander(f"Skill Review: {row['Name']} ({row['Category']})"):
                filename = row['Filename']
                candidate_skills = resume_skills_map.get(filename, [])
                
                matched_req = [s for s in st.session_state.jd_required_skills if s in candidate_skills]
                missing_req = [s for s in st.session_state.jd_required_skills if s not in candidate_skills]
                matched_pref = [s for s in st.session_state.jd_preferred_skills if s in candidate_skills]
                missing_pref = [s for s in st.session_state.jd_preferred_skills if s not in candidate_skills]
                
                st.markdown(f"**✅ Matched Required:** {', '.join(matched_req) if matched_req else 'None'}")
                if missing_req:
                    st.error(f"**❌ Missing Required:** {', '.join(missing_req)}")
                
                st.markdown(f"**✅ Matched Preferred:** {', '.join(matched_pref) if matched_pref else 'None'}")
                if missing_pref:
                    st.warning(f"**⚠️ Missing Preferred:** {', '.join(missing_pref)}")

    with tab4:
        st.markdown("#### Responsible AI: Bias Warnings")
        st.info("The system highlights potential personal identifiers (e.g., age, gender, race) found in the resume. These elements are explicitly excluded from scoring to promote objective evaluation.")
        
        for fname in results_df_display['Filename']:
            warnings = bias_warnings_map.get(fname, [])
            c_name = resume_ner_map[fname].get('name', fname)
            if warnings:
                with st.expander(f"⚠️ {c_name} - Flagged Identifiers"):
                    for w in warnings:
                        st.write(f"- {w}")
            else:
                st.markdown(f"✅ **{c_name}**: No obvious bias identifiers detected.")

    with tab5:
        st.markdown("#### Interview Question Generator")
        for fname in results_df_display['Filename']:
            c_name = resume_ner_map[fname].get('name', fname)
            with st.expander(f"🎙️ Interview Script for {c_name}"):
                q_dict = questions_map.get(fname, {})
                for category, questions in q_dict.items():
                    st.markdown(f"**{category} Questions:**")
                    for i, q in enumerate(questions, 1):
                        st.write(f"{i}. {q}")
                        
    with tab6:
        st.markdown("#### Export Final Report")
        st.write("Download the comprehensive screening results, including all skill gaps, bias warnings, and scoring breakdowns.")
        csv_df = build_export_dataframe(results_df_display)
        csv = csv_df.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="📥 Download CSV Report", 
            data=csv, 
            file_name="hirewise_screening_results.csv", 
            mime="text/csv",
            use_container_width=True
        )