#!/usr/bin/env python3
"""
Data Cleaning & Preprocessing for Job Market Analytics
- Normalizes text
- Handles missing values
- Deduplicates jobs
- Parses salary info (optional)
"""

import pandas as pd
import re
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parents[0] / "data"
RAW_CSV = DATA_DIR / "raw_jobs.csv"
CLEANED_CSV = DATA_DIR / "cleaned_jobs.csv"

def load_raw(csv_path=RAW_CSV):
    """Load raw jobs CSV"""
    df = pd.read_csv(csv_path)
    print(f"[INFO] Loaded {len(df)} rows from {csv_path}")
    return df

def normalize_columns(df):
    """Standardize column names for internal consistency"""
    mapping = {
        "job_title": "title",
        "company_location": "location",    # company location
        "salary": "salary",
        "description": "description_snippet"  # Kaggle CSV may not have description, so you can skip if not present
    }
    # Apply mapping only for columns that exist
    existing_cols = {k: v for k, v in mapping.items() if k in df.columns}
    df = df.rename(columns=existing_cols)
    return df


def clean_text(text):
    """Lowercase, remove excessive whitespace, special chars"""
    if pd.isnull(text):
        return ""
    text = text.lower()
    text = re.sub(r"\s+", " ", text)        # collapse multiple spaces
    text = re.sub(r"[^a-z0-9 ,.#@()-]", "", text)  # remove weird chars
    return text.strip()

def clean_salary(salary_str):
    """Optional: parse salary ranges to numeric min/max"""
    if pd.isnull(salary_str) or not isinstance(salary_str, str):
        return None, None
    # remove commas and currency symbols
    salary_str = salary_str.replace(",", "").replace("₹", "").replace("$", "")
    # find numbers
    numbers = re.findall(r"\d+", salary_str)
    numbers = [int(n) for n in numbers]
    if len(numbers) == 0:
        return None, None
    if len(numbers) == 1:
        return numbers[0], numbers[0]
    # if range given
    return numbers[0], numbers[1]

def preprocess(df):
    """Full preprocessing pipeline"""
    df = normalize_columns(df)

    # clean text columns
    for col in ["title", "company", "location", "description_snippet"]:
        if col in df.columns:
            df[col] = df[col].apply(clean_text)

    # handle salary parsing
    if "salary" in df.columns:
        df[["salary_min", "salary_max"]] = df["salary"].apply(
            lambda x: pd.Series(clean_salary(x))
        )

    # drop duplicates based on title+company+location
   # drop duplicates based on title+location
    df = df.drop_duplicates(subset=["title", "location"], keep="first")


    # reset index
    df = df.reset_index(drop=True)
    return df

def save_cleaned(df, path=CLEANED_CSV):
    df.to_csv(path, index=False)
    print(f"[INFO] Saved cleaned data to {path} ({len(df)} rows)")

if __name__ == "__main__":
    df_raw = load_raw()
    df_clean = preprocess(df_raw)
    save_cleaned(df_clean)
