"""
Module for calculating resume match scores.
Responsible for analyzing the keyword gaps and calculating the cosine similarity
between resume embeddings and job description embeddings.
"""

from modules.embedder import compute_similarity

def section_scores(resume_sections: dict, jd_text: str) -> dict:
    """
    Scores each individual resume section against the JD.
    Returns a dictionary of section names to similarity scores.
    """
    scores = {}
    for sec, text in resume_sections.items():
        if text.strip():
            scores[sec] = compute_similarity(text, jd_text)
        else:
            scores[sec] = 0.0
    return scores
