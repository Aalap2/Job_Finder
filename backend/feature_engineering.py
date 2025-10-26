#!/usr/bin/env python3
"""
Step 3: Feature Engineering & Skill Extraction
- Extract key skills from title/description
- Create text embeddings for recommendation
"""

import pandas as pd
from pathlib import Path
from sentence_transformers import SentenceTransformer
from flashtext import KeywordProcessor
import pickle

DATA_DIR = Path(__file__).resolve().parents[0] / "data"
CLEANED_CSV = DATA_DIR / "cleaned_jobs.csv"
FEATURES_PICKLE = DATA_DIR / "job_features.pkl"

# Example skill list, can expand to 200+ common skills
SKILL_LIST = [
    "python", "r", "sql", "excel", "power bi", "tableau",
    "machine learning", "deep learning", "nlp", "tensorflow",
    "pytorch", "spark", "hadoop", "aws", "azure", "data analysis",
    "data visualization", "statistics", "regression", "classification",
    "etl", "sql server", "postgresql", "mongodb", "bigquery"
]

def load_cleaned_data(path=CLEANED_CSV):
    df = pd.read_csv(path)
    print(f"[INFO] Loaded {len(df)} rows from cleaned CSV")
    return df

def extract_skills(df, skill_list=SKILL_LIST):
    """
    Use FlashText to extract skills from title + description
    Returns df with 'skills' column as a list of skills
    """
    kp = KeywordProcessor(case_sensitive=False)
    for skill in skill_list:
        kp.add_keyword(skill)

    skills_column = []
    for _, row in df.iterrows():
        text = str(row.get("title", "")) + " " + str(row.get("description_snippet", ""))
        found = kp.extract_keywords(text)
        skills_column.append(list(set(found)))  # unique skills

    df["skills"] = skills_column
    return df


def create_embeddings(df, model_name="all-MiniLM-L6-v2"):
    """
    Create sentence embeddings for recommendation
    Uses title + description (if exists) as input
    """
    model = SentenceTransformer(model_name)

    # Use description_snippet if exists, else empty string
    if "description_snippet" in df.columns:
        text_data = df["title"].fillna("") + " " + df["description_snippet"].fillna("")
    else:
        text_data = df["title"].fillna("")

    embeddings = model.encode(text_data.tolist(), show_progress_bar=True)
    df["embedding"] = list(embeddings)  # store as list for later
    return df


def save_features(df, path=FEATURES_PICKLE):
    with open(path, "wb") as f:
        pickle.dump(df, f)
    print(f"[INFO] Saved feature dataframe with embeddings to {path}")

if __name__ == "__main__":
    df = load_cleaned_data()
    df = extract_skills(df)
    df = create_embeddings(df)
    save_features(df)
