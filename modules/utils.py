"""
Utility module containing common helper functions used across the application.
Includes functionalities for data visualization, formatting, and general operations.
"""

import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np

def create_keyword_plot(keywords: list, color: str, title: str):
    """
    Creates a simple horizontal bar chart for the given top keywords.
    """
    if not keywords:
        fig, ax = plt.subplots(figsize=(4, 2))
        ax.text(0.5, 0.5, 'No keywords to show', ha='center', va='center')
        ax.axis('off')
        return fig
        
    top_kws = keywords[:10]
    top_kws.reverse()
    
    values = [1] * len(top_kws)
    
    fig, ax = plt.subplots(figsize=(5, max(3, len(top_kws)*0.4)))
    sns.barplot(x=values, y=top_kws, color=color, ax=ax)
    ax.set_title(title)
    ax.set_xticks([])
    ax.spines['right'].set_visible(False)
    ax.spines['top'].set_visible(False)
    ax.spines['bottom'].set_visible(False)
    plt.tight_layout()
    return fig

def create_gauge_chart(score: float):
    # Colors: Red, Yellow, Green
    colors = ['#ff4d4d', '#ffcc00', '#33cc33']
    
    fig, ax = plt.subplots(figsize=(4, 2.5), subplot_kw={'projection': 'polar'})
    
    angle = np.pi - (score / 100) * np.pi
    
    ax.barh(1, np.pi/2, left=np.pi/2, height=0.4, color=colors[0])
    ax.barh(1, np.pi/4, left=np.pi/4, height=0.4, color=colors[1])
    ax.barh(1, np.pi/4, left=0, height=0.4, color=colors[2])
    
    ax.annotate('', xy=(angle, 1.0), xytext=(0, 0),
                arrowprops=dict(facecolor='black', width=3, headwidth=8, headlength=10))
    
    ax.set_axis_off()
    ax.text(np.pi/2, -0.4, f'{score}%', ha='center', va='center', fontsize=20, fontweight='bold')
    plt.tight_layout()
    return fig

def create_radar_chart(section_scores: dict):
    categories = list(section_scores.keys())
    values = list(section_scores.values())
    
    if not categories:
        fig, ax = plt.subplots(figsize=(4, 4))
        ax.text(0.5, 0.5, 'No section scores', ha='center', va='center')
        ax.axis('off')
        return fig
        
    N = len(categories)
    
    values += values[:1]
    angles = [n / float(N) * 2 * np.pi for n in range(N)]
    angles += angles[:1]
    
    fig, ax = plt.subplots(figsize=(5, 5), subplot_kw={'projection': 'polar'})
    
    plt.xticks(angles[:-1], [c.capitalize() for c in categories])
    
    ax.set_rlabel_position(0)
    plt.yticks([25, 50, 75, 100], ["25", "50", "75", "100"], color="grey", size=7)
    plt.ylim(0, 100)
    
    ax.plot(angles, values, linewidth=1, linestyle='solid', color='dodgerblue')
    ax.fill(angles, values, 'dodgerblue', alpha=0.1)
    
    plt.title("Section Match Scores", y=1.1)
    plt.tight_layout()
    return fig

def generate_pdf_report(match_score: float, matched_kw: list, missing_kw: list, suggestions: dict, overall_tips: str) -> bytes:
    from fpdf import FPDF
    
    def clean_text(text: str) -> str:
        if not isinstance(text, str):
            text = str(text)
        # Manually normalize common smart quotes and dashes that frequently break core FPDF Helvetica
        text = text.replace("—", "-").replace("–", "-").replace("’", "'").replace("‘", "'")
        text = text.replace("“", '"').replace("”", '"').replace("⚠️", "[Warning]")
        
        # FPDF exception fix: prevent "Not enough horizontal space" by injecting
        # a space into any massive unbroken string (like URLs or unparsed JSON tokens)
        import re
        text = re.sub(r'(\S{30})', r'\1 ', text)
        
        return text.encode('latin-1', 'replace').decode('latin-1')
        
    class PDFReport(FPDF):
        def header(self):
            self.set_font("helvetica", "B", 18)
            self.cell(self.epw, 10, clean_text("AI Resume Analysis Report"), align="C", new_x="LMARGIN", new_y="NEXT")
            self.ln(5)
            
    pdf = PDFReport()
    pdf.set_margins(10, 10, 10)
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=15)
    
    # Overview
    pdf.set_font("helvetica", "B", 14)
    pdf.cell(pdf.epw, 10, clean_text("Overview"), new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("helvetica", "", 12)
    pdf.ln(1)
    pdf.set_x(pdf.l_margin)
    pdf.multi_cell(pdf.epw, 8, clean_text(f"Overall Match Score: {match_score}%"))
    pdf.ln(2)
    
    # Keywords
    pdf.set_font("helvetica", "B", 14)
    pdf.cell(pdf.epw, 10, clean_text("Keyword Match"), new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("helvetica", "", 12)
    matched_str = ', '.join(matched_kw) if matched_kw else 'None'
    pdf.ln(1)
    pdf.set_x(pdf.l_margin)
    pdf.multi_cell(pdf.epw, 8, clean_text(f"Matched Keywords: {matched_str}"))
    missing_str = ', '.join(missing_kw) if missing_kw else 'None'
    pdf.ln(1)
    pdf.set_x(pdf.l_margin)
    pdf.multi_cell(pdf.epw, 8, clean_text(f"Missing Keywords: {missing_str}"))
    pdf.ln(5)
    
    # Suggestions
    pdf.set_font("helvetica", "B", 14)
    pdf.cell(pdf.epw, 10, clean_text("Section-by-Section Rewrite Suggestions"), new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("helvetica", "", 11)
    for sec, sugg in suggestions.items():
        pdf.set_font("helvetica", "B", 12)
        pdf.cell(pdf.epw, 8, clean_text(f"[{sec.upper()}]"), new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("helvetica", "", 11)
        pdf.ln(1)
        pdf.set_x(pdf.l_margin)
        pdf.multi_cell(pdf.epw, 6, clean_text(sugg))
        pdf.ln(4)
        
    pdf.ln(5)
    
    # Overall Tips
    pdf.set_font("helvetica", "B", 14)
    pdf.cell(pdf.epw, 10, clean_text("Overall Tips"), new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("helvetica", "", 11)
    pdf.ln(1)
    pdf.set_x(pdf.l_margin)
    pdf.multi_cell(pdf.epw, 6, clean_text(overall_tips))
    
    return bool(pdf.output()) and pdf.output() or pdf.output()
