"""
Module for parsing text from documents.
Responsible for handling PDF files and raw text inputs, extracting clean string 
representations from uploaded resumes and job descriptions.
"""

import re
import pdfplumber

def extract_text_from_pdf(file) -> str:
    """
    Extracts text from a PDF file page by page and cleans it.
    - Removes extra whitespace
    - Fixes broken line breaks
    - Strips headers/footers (lines under 20 chars)
    """
    full_text = []
    
    with pdfplumber.open(file) as pdf:
        for page in pdf.pages:
            text = page.extract_text()
            if not text:
                continue
                
            lines = text.split('\n')
            clean_lines = []
            
            for line in lines:
                s_line = line.strip()
                if not s_line:
                    continue
                    
                # Strip headers/footers (lines under 20 chars)
                # Keep short lines if they look like section headers
                if len(s_line) < 20:
                    is_header = bool(re.search(r'\b(summary|objective|profile|skills|technologies|experience|employment|education|academics|projects|certifications|licenses)\b', s_line, re.IGNORECASE))
                    if not is_header:
                        continue
                        
                # Remove extra internal whitespace
                s_line = re.sub(r'[ \t]+', ' ', s_line)
                clean_lines.append(s_line)
                
            full_text.append('\n'.join(clean_lines))
            
    combined = '\n'.join(full_text)
    
    # Fix broken line breaks: line ends without punctuation and next line starts with lowercase
    combined = re.sub(r'([^\.;:,!?])\n([a-z])', r'\1 \2', combined)
    
    return combined.strip()

def parse_resume_sections(text: str) -> dict:
    """
    Uses regex and keyword matching to split the resume into sections.
    """
    sections = {
        'summary': '',
        'skills': '',
        'experience': '',
        'education': '',
        'projects': '',
        'certifications': ''
    }
    
    # Regex patterns for section headers
    patterns = {
        'summary': r'^(?:summary|objective|profile|about me)\s*:*$',
        'skills': r'^(?:skills|technologies|technical skills|core competencies)\s*:*$',
        'experience': r'^(?:experience|employment|work history|professional experience)\s*:*$',
        'education': r'^(?:education|academic background|academics)\s*:*$',
        'projects': r'^(?:projects|academic projects|personal projects)\s*:*$',
        'certifications': r'^(?:certifications|certificates|licenses)\s*:*$'
    }
    
    current_section = None
    lines = text.split('\n')
    
    for line in lines:
        s_line = line.strip().lower()
        
        matched_section = None
        # Fast strict match for exact header lines
        for sec, pattern in patterns.items():
            if re.match(pattern, s_line):
                matched_section = sec
                break
                
        # Loose match for slightly dirty header lines
        if not matched_section and len(s_line) < 40:
            for sec, pattern in patterns.items():
                robust_pattern = pattern.replace('^', r'\b').replace('$', r'\b')
                if re.search(robust_pattern, s_line):
                    matched_section = sec
                    break

        if matched_section:
            current_section = matched_section
        elif current_section:
            # Append line to the current section
            sections[current_section] += line + '\n'
            
    # Clean up extracted texts
    for k in sections:
        sections[k] = sections[k].strip()
        
    return sections
