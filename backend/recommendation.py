#!/usr/bin/env python3
"""
Step 4: Resume Parsing & Job Recommendation
- Parse resume (PDF/DOCX)
- Extract skills
- Compute similarity with job embeddings
- Return top N recommended jobs
"""

import pandas as pd
import pickle
from pathlib import Path
from sentence_transformers import SentenceTransformer
from flashtext import KeywordProcessor
import docx
import PyPDF2
import re

DATA_DIR = Path(__file__).resolve().parents[0] / "data"
FEATURES_PICKLE = DATA_DIR / "job_features.pkl"

# Example skill list (same as Step 3)
SKILL_LIST = [
    "python", "r", "sql", "excel", "power bi", "tableau",
    "machine learning", "deep learning", "nlp", "tensorflow",
    "pytorch", "spark", "hadoop", "aws", "azure", "data analysis",
    "data visualization", "statistics", "regression", "classification",
    "etl", "sql server", "postgresql", "mongodb", "bigquery"
]

# Load precomputed job embeddings
with open(FEATURES_PICKLE, "rb") as f:
    jobs_df = pickle.load(f)

# Load embedding model
MODEL_NAME = "all-MiniLM-L6-v2"
model = SentenceTransformer(MODEL_NAME)


# -----------------------------
# Resume Parsing
# -----------------------------
def extract_text_from_pdf(file_path):
    text = ""
    with open(file_path, "rb") as f:
        reader = PyPDF2.PdfReader(f)
        for page in reader.pages:
            text += page.extract_text() + " "
    return text

def extract_text_from_docx(file_path):
    doc = docx.Document(file_path)
    text = ""
    for para in doc.paragraphs:
        text += para.text + " "
    return text

def extract_resume_text(file_path):
    file_path = Path(file_path)
    if file_path.suffix.lower() == ".pdf":
        return extract_text_from_pdf(file_path)
    elif file_path.suffix.lower() == ".docx":
        return extract_text_from_docx(file_path)
    else:
        raise ValueError("Unsupported file format. Use PDF or DOCX.")

# -----------------------------
# Skill Extraction
# -----------------------------
def clean_text(text):
    text = text.lower()
    text = re.sub(r"\s+", " ", text)
    text = re.sub(r"[^a-z0-9 ,.#@()-]", "", text)
    return text.strip()

def extract_skills_from_text(text, skill_list=SKILL_LIST):
    kp = KeywordProcessor(case_sensitive=False)
    for skill in skill_list:
        kp.add_keyword(skill)
    found = kp.extract_keywords(text)
    return list(set(found))

# -----------------------------
# Recommendation
# -----------------------------
def recommend_jobs(resume_file, top_n=5):
    # Parse resume
    resume_text = extract_resume_text(resume_file)
    resume_text_clean = clean_text(resume_text)

    # Extract skills from resume
    resume_skills = extract_skills_from_text(resume_text_clean)

    # Create embedding for resume
    resume_embedding = model.encode([resume_text_clean])[0]

    # Compute cosine similarity with jobs
    import numpy as np
    job_embeddings = np.vstack(jobs_df["embedding"].values)
    # cosine similarity
    from sklearn.metrics.pairwise import cosine_similarity
    sims = cosine_similarity([resume_embedding], job_embeddings)[0]

    # Add similarity to dataframe
    jobs_df["similarity"] = sims

    # Rank by similarity + number of matching skills
    def skill_overlap(row):
        return len(set(row["skills"]).intersection(resume_skills))

    jobs_df["skill_match"] = jobs_df.apply(skill_overlap, axis=1)
    # simple scoring: similarity + 0.1*skill_match
    jobs_df["score"] = jobs_df["similarity"] + 0.1 * jobs_df["skill_match"]

    top_jobs = jobs_df.sort_values(by="score", ascending=False).head(top_n)
    return top_jobs[["title", "location", "skills", "score"]]

# -----------------------------
# Example usage
# -----------------------------
if __name__ == "__main__":
    resume_file = r"C:\Users\aalap\OneDrive\Desktop\Job_market_project\job_market_ai\backend\sample_resume.pdf"  # replace with your resume path
    recommendations = recommend_jobs(resume_file, top_n=5)
    print(recommendations)
