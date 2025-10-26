# import streamlit as st
# from backend.recommendation import recommend_jobs
# from backend.cover_letter import generate_cover_letter
# from pathlib import Path
# import tempfile

# st.set_page_config(page_title="Job Recommendation AI", layout="wide")
# st.title("🧑‍💻 Personalized Job Recommendation AI")

# st.markdown(
#     """
# Upload your **resume (PDF or DOCX)**, and the system will recommend the top matching jobs from our database.
# """
# )

# # -----------------------------
# # Resume upload
# # -----------------------------
# uploaded_file = st.file_uploader("Upload your resume", type=["pdf", "docx"])

# if uploaded_file is not None:
#     # Save uploaded file temporarily
#     with tempfile.NamedTemporaryFile(delete=False, suffix=f".{uploaded_file.name.split('.')[-1]}") as tmp_file:
#         tmp_file.write(uploaded_file.read())
#         tmp_resume_path = tmp_file.name

#     st.info("Resume uploaded successfully. Generating recommendations...")

#     # -----------------------------
#     # Call recommendation function
#     # -----------------------------
#     try:
#         recommendations = recommend_jobs(tmp_resume_path, top_n=5)
#         st.success("✅ Recommendations generated!")

#         # Display results
#         st.subheader("Top 5 Recommended Jobs")
#         st.dataframe(recommendations)

#         # Optionally: show skills overlap
#         st.subheader("Skills detected in your resume")
#         import re
#         from backend.recommendation import extract_resume_text, extract_skills_from_text
#         resume_text = extract_resume_text(tmp_resume_path)
#         resume_skills = extract_skills_from_text(resume_text)
#         st.write(resume_skills)

#     except Exception as e:
#         st.error(f"Error: {e}")
#         st.subheader("Generate Cover Letter")
# applicant_name = st.text_input("Enter your name", "Aalap Dave")
# selected_job_index = st.number_input(
#     "Select job number for cover letter (1-5)", min_value=1, max_value=5, value=1
# )

# if st.button("Generate Cover Letter"):
#     job_row = recommendations.iloc[selected_job_index - 1]
#     letter = generate_cover_letter(
#         applicant_name=applicant_name,
#         job_title=job_row["title"],
#         company_location=job_row["location"],
#         resume_skills=resume_skills
#     )
#     st.text_area("Your Cover Letter", value=letter, height=300)
import streamlit as st
from backend.recommendation import recommend_jobs, extract_resume_text, extract_skills_from_text
from backend.cover_letter import generate_cover_letter
from pathlib import Path
import tempfile

st.set_page_config(page_title="Job Recommendation AI", layout="wide")
st.title("🧑‍💻 Personalized Job Recommendation AI")

st.markdown(
    """
Upload your **resume (PDF or DOCX)**, and the system will recommend the top matching jobs from our database.
You can also generate a **personalized cover letter** for any of the recommended jobs.
"""
)

# -----------------------------
# Resume upload
# -----------------------------
uploaded_file = st.file_uploader("Upload your resume", type=["pdf", "docx"])

if uploaded_file is not None:
    # Save uploaded file temporarily
    with tempfile.NamedTemporaryFile(delete=False, suffix=f".{uploaded_file.name.split('.')[-1]}") as tmp_file:
        tmp_file.write(uploaded_file.read())
        tmp_resume_path = tmp_file.name

    st.info("Resume uploaded successfully. Generating recommendations...")

    try:
        # -----------------------------
        # Job Recommendations
        # -----------------------------
        recommendations = recommend_jobs(tmp_resume_path, top_n=5)
        st.success("✅ Top 5 Job Recommendations")

        st.dataframe(recommendations)

        # Extract skills from resume
        resume_text = extract_resume_text(tmp_resume_path)
        resume_skills = extract_skills_from_text(resume_text)
        st.subheader("Skills detected in your resume")
        st.write(resume_skills)

        # -----------------------------
        # Cover Letter Generation
        # -----------------------------
        st.subheader("Generate Cover Letter")
        applicant_name = st.text_input("Enter your name", "Aalap Dave")
        selected_job_index = st.number_input(
            "Select job number for cover letter (1-5)", min_value=1, max_value=5, value=1
        )

        if st.button("Generate Cover Letter"):
            job_row = recommendations.iloc[selected_job_index - 1]
            letter = generate_cover_letter(
                applicant_name=applicant_name,
                job_title=job_row["title"],
                company_location=job_row["location"],
                resume_skills=resume_skills
            )
            st.text_area("Your Cover Letter", value=letter, height=300)

    except Exception as e:
        st.error(f"Error: {e}")
