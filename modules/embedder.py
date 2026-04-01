"""
Module for generating text embeddings.
Responsible for utilizing sentence-transformers to convert parsed text 
into vector representations for downstream similarity calculations.
"""

import streamlit as st
import numpy as np
import spacy
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

@st.cache_resource
def get_embedder():
    """
    Loads and caches the 'all-MiniLM-L6-v2' model using Streamlit's cache
    so it only loads once per session.
    """
    return SentenceTransformer('all-MiniLM-L6-v2')

@st.cache_resource
def get_spacy_model():
    """
    Loads and caches the en_core_web_sm spaCy model.
    Downloads it if not found locally.
    """
    try:
        return spacy.load("en_core_web_sm")
    except OSError:
        from spacy.cli import download
        download("en_core_web_sm")
        return spacy.load("en_core_web_sm")

def embed_text(text: str) -> np.ndarray:
    """
    Returns the embedding vector for a given string.
    """
    model = get_embedder()
    return model.encode(text)

def compute_similarity(resume_text: str, jd_text: str) -> float:
    """
    Embeds both texts and returns the cosine similarity as a percentage (0-100),
    rounded to 1 decimal place.
    """
    if not resume_text.strip() or not jd_text.strip():
        return 0.0
        
    model = get_embedder()
    res_emb = model.encode([resume_text])
    jd_emb = model.encode([jd_text])
    
    sim = cosine_similarity(res_emb, jd_emb)[0][0]
    
    return round(float(sim * 100), 1)

def get_keyword_gaps(resume_text: str, jd_text: str) -> dict:
    """
    Extracts noun chunks and named entities from both texts using spaCy.
    Compares JD keywords against resume keywords using semantic similarity.
    Returns a dictionary of matched and missing JD keywords.
    """
    nlp = get_spacy_model()
    
    def extract_keywords(text):
        doc = nlp(text)
        keywords = set()
        for chunk in doc.noun_chunks:
            clean_text = chunk.text.strip().lower()
            if len(clean_text) > 2:
                keywords.add(clean_text)
        for ent in doc.ents:
            clean_text = ent.text.strip().lower()
            if len(clean_text) > 2:
                keywords.add(clean_text)
        return list(keywords)
        
    jd_keywords = extract_keywords(jd_text)
    resume_keywords = extract_keywords(resume_text)
    
    if not jd_keywords:
        return {"missing": [], "matched": []}
    if not resume_keywords:
        return {"missing": jd_keywords, "matched": []}
        
    model = get_embedder()
    jd_embs = model.encode(jd_keywords)
    res_embs = model.encode(resume_keywords)
    
    # sim_matrix shape: (len(jd_keywords), len(resume_keywords))
    sim_matrix = cosine_similarity(jd_embs, res_embs)
    
    matched = []
    missing = []
    
    for i, jd_term in enumerate(jd_keywords):
        max_sim = np.max(sim_matrix[i])
        if max_sim >= 0.75:
            matched.append(jd_term)
        else:
            missing.append(jd_term)
            
    return {"missing": missing, "matched": matched}
