"""
Module for interacting with Large Language Model APIs.
Responsible for constructing prompts and calling LLM endpoints (like Google Gemini) 
to generate personalized resume improvement suggestions and feedback.
"""

import os
import streamlit as st
from dotenv import load_dotenv
import google.generativeai as genai

# Load environment variables
load_dotenv()

def get_gemini_api_key():
    # Use environment variable first, falback to Streamlit secrets (for cloud deployment)
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        try:
            api_key = st.secrets["GEMINI_API_KEY"]
        except Exception:
            pass
    return api_key

def get_gemini_model():
    api_key = get_gemini_api_key()
    if api_key and api_key != "your_gemini_api_key_here":
        genai.configure(api_key=api_key)
    return genai.GenerativeModel("gemini-2.5-flash")

def get_resume_suggestions(resume_sections: dict, jd_text: str, missing_keywords: list) -> dict:
    """
    Builds a prompt for specific resume sections and calls the Gemini API
    to get 2 specific rewrite suggestions per section.
    """
    model = get_gemini_model()
    suggestions = {}
    
    sections_to_check = ["summary", "experience", "skills", "projects"]
    
    for section in sections_to_check:
        content = resume_sections.get(section, "").strip()
        
        if not content:
            suggestions[section] = "No content found for this section."
            continue
            
        prompt = (
            f"You are an expert resume reviewer and career coach.\n\n"
            f"Here is the candidate's current '{section}' section:\n{content}\n\n"
            f"Here is the target job description:\n{jd_text}\n\n"
            f"The candidate is missing these key terms in their resume: {', '.join(missing_keywords)}\n\n"
            f"Please provide exactly 2 specific rewrite suggestions for the '{section}' section in bullet point format. "
            f"Focus on incorporating the missing keywords where appropriate. "
            f"Be concise, use strong action verbs, and add quantification where possible."
        )
        
        try:
            response = model.generate_content(prompt)
            suggestions[section] = response.text.strip()
        except Exception as e:
            suggestions[section] = f"Could not generate suggestion. Error: {str(e)}"
            
    return suggestions

def get_overall_tips(score: float, missing: list) -> str:
    """
    Returns 3 high-level resume tips based on the matching score range using the LLM.
    """
    model = get_gemini_model()
    
    prompt = (
        f"You are an expert career coach.\n"
        f"A candidate received a resume match score of {score}% against a job description.\n"
        f"They are missing the following key skills: {', '.join(missing[:5]) if missing else 'None'}.\n"
        f"Provide exactly 3 high-level, actionable resume improvement tips based on this score. "
        f"Format the tips as bullet points."
    )
    
    try:
        response = model.generate_content(prompt)
        return response.text.strip()
    except Exception as e:
        return f"Could not generate suggestion. Error: {str(e)}"
