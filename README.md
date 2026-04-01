# AI-Powered Resume Analyser

## Description
An intelligent web application that analyzes your resume against a job description. It assigns a match score, highlights matching and missing keywords, provides a detailed breakdown of scores per resume section using radar charts, and generates intelligent rewrite suggestions using GPT-3.5-turbo.

## Features
- **PDF Resume Parsing**: Extracts structured text accurately using `pdfplumber`.
- **Semantic Keyword Gap Analysis**: Uses `sentence-transformers` and `spaCy` to compute contextual similarity for keywords, bypassing strict exact-matching.
- **Visual Analytics**: Interactive match score gauge, horizontal keyword bar charts, and section-by-section radar charts via `matplotlib`.
- **Actionable AI Feedback**: Direct connection to OpenAI's GPT for bullet-point rewrite suggestions tailored to the missing keywords.
- **Exportable Reports**: Generate and download a plaintext critique of your resume.

## Tech Stack
- **Frontend**: Streamlit
- **Natural Language Processing**: spaCy, Sentence-Transformers (HuggingFace)
- **Machine Learning / Math**: scikit-learn, numpy
- **LLM Integration**: OpenAI API
- **Visualizations**: matplotlib, seaborn
- **Utilities**: pdfplumber, python-dotenv

## Setup Instructions
1. Clone this repository to your local machine.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Download the necessary `spaCy` English model:
   ```bash
   python -m spacy download en_core_web_sm
   ```
4. Create a `.env` file in the root directory and add your OpenAI key:
   ```env
   OPENAI_API_KEY=your_openai_api_key_here
   ```

*(For Streamlit Cloud deployment, ignore `.env` and use the built-in [Streamlit Secrets](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/secrets-management) tab to configure your `OPENAI_API_KEY`.)*

## How to Run
Run the Streamlit application using the command:
```bash
streamlit run app.py
```
