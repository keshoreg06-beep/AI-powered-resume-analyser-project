"""
Main application entry point for the AI-powered Resume Analyser web app.
This module sets up the Streamlit UI and orchestrates the different components
(parsing, embedding, scoring, and LLM suggestions) to provide resume analysis against job descriptions.
"""

import os
import streamlit as st
from dotenv import load_dotenv

from modules.parser import extract_text_from_pdf, parse_resume_sections
from modules.embedder import compute_similarity, get_keyword_gaps
from modules.llm import get_resume_suggestions, get_overall_tips
from modules.utils import create_keyword_plot, create_gauge_chart, create_radar_chart, generate_pdf_report
from modules.scorer import section_scores

# Need to set page config first
st.set_page_config(page_title="AI Resume Analyser", page_icon="📄", layout="wide")

st.title("AI Resume Analyser")
st.subheader("Paste a job description and upload your resume to get an instant match score and improvement suggestions.")

with st.sidebar:
    st.header("Configuration")
    api_key_input = st.text_input(
        "Gemini API Key", 
        type="password", 
        help="Leave blank if using .env or Streamlit secrets"
    )
    
    st.header("Upload Inputs")
    uploaded_file = st.file_uploader("Upload your resume (PDF)", type=["pdf"])
    jd_text = st.text_area("Job Description", height=200, placeholder="Paste the full job description here...")
    analyze_btn = st.button("Analyse Resume")
    
    # We create empty placeholders to fill after the analysis is done.
    placeholder_gauge = st.empty()
    placeholder_download = st.empty()
    
    st.markdown("---")
    st.markdown("### About")
    st.markdown("This app uses sentence-transformers to semantically match resume keywords and Gemini to generate tailored rewrite suggestions.")

if api_key_input:
    os.environ["GEMINI_API_KEY"] = api_key_input

if analyze_btn:
    # Safely check if Gemini API Key is loaded
    api_key_check = os.environ.get("GEMINI_API_KEY")
    if not api_key_check:
        try:
            api_key_check = st.secrets.get("GEMINI_API_KEY")
        except Exception:
            pass
            
    if not uploaded_file:
        st.error("Please upload a PDF resume.")
    elif not jd_text.strip():
        st.error("Please paste the job description.")
    elif not api_key_check or api_key_check == "your_gemini_api_key_here":
        st.error("Gemini API Key is missing! Please provide it in the sidebar or via your .env file.")
    else:
        with st.spinner("Analysing your resume..."):
            try:
                # 1. Parse PDF
                resume_text = extract_text_from_pdf(uploaded_file)
                if not resume_text.strip():
                    st.error("Could not extract any text from the uploaded PDF. Please try a different file.")
                    st.stop()
                    
                resume_sections = parse_resume_sections(resume_text)
                
                # 2. Embedding + Scoring
                match_score = compute_similarity(resume_text, jd_text)
                gaps = get_keyword_gaps(resume_text, jd_text)
                matched_kw = gaps["matched"]
                missing_kw = gaps["missing"]
                
                # 3. Section Radar
                sec_scores = section_scores(resume_sections, jd_text)
                
                # 4. LLM Suggestions & Tips
                suggestions = get_resume_suggestions(resume_sections, jd_text, missing_kw)
                overall_tips = get_overall_tips(match_score, missing_kw)
                
                # Store globally in session state so reloads (like PDF downloading) avoid wiping the UI
                st.session_state['analysis_done'] = True
                st.session_state['match_score'] = match_score
                st.session_state['matched_kw'] = matched_kw
                st.session_state['missing_kw'] = missing_kw
                st.session_state['sec_scores'] = sec_scores
                st.session_state['suggestions'] = suggestions
                st.session_state['overall_tips'] = overall_tips
                
            except Exception as e:
                st.error(f"An unexpected error occurred during analysis: {str(e)}")

# Conditionally render the entire UI dynamically based on the session state!
if st.session_state.get('analysis_done'):
    match_score = st.session_state['match_score']
    matched_kw = st.session_state['matched_kw']
    missing_kw = st.session_state['missing_kw']
    sec_scores = st.session_state['sec_scores']
    suggestions = st.session_state['suggestions']
    overall_tips = st.session_state['overall_tips']
    
    # --- SIDEBAR UPDATES ---
    with placeholder_gauge:
        st.markdown("### Match Score")
        gauge_fig = create_gauge_chart(match_score)
        st.pyplot(gauge_fig)
        
    with placeholder_download:
        pdf_bytes = generate_pdf_report(match_score, matched_kw, missing_kw, suggestions, overall_tips)
        st.download_button(
            label="Download PDF Report",
            data=pdf_bytes,
            file_name="resume_analysis_report.pdf",
            mime="application/pdf"
        )
    
    # --- MAIN PANEL RENDERING ---
    st.markdown("### Analysis Results")
    col1, col2, col3 = st.columns(3)
    col1.metric("Match Score", f"{match_score}%")
    col2.metric("Matched Keywords", len(matched_kw))
    col3.metric("Missing Keywords", len(missing_kw))
    
    st.markdown("---")
    
    st.markdown("### Match Breakdown & Keywords")
    plot_col1, plot_col2, plot_col3 = st.columns([1, 1, 1])
    
    with plot_col1:
        radar_fig = create_radar_chart(sec_scores)
        st.pyplot(radar_fig)
    
    with plot_col2:
        fig_missing = create_keyword_plot(missing_kw, "salmon", "Top 10 Missing Keywords")
        st.pyplot(fig_missing)
        
    with plot_col3:
        fig_matched = create_keyword_plot(matched_kw, "lightgreen", "Top 10 Matched Keywords")
        st.pyplot(fig_matched)
        
    st.markdown("---")
    
    st.markdown("### Section-by-Section Rewrite Suggestions")
    for section, sugg in suggestions.items():
        with st.expander(f"Suggestions for: {section.capitalize()}"):
            st.write(sugg)
            
    st.markdown("---")
    
    st.info(f"**Overall Tips:**\n\n{overall_tips}")
