"""
Step 5: Automated Cover Letter Generation
- Generate personalized cover letter using user resume skills + target job
"""

import re

# -----------------------------
# Text cleaning
# -----------------------------
def clean_text(text):
    text = text.lower()
    text = re.sub(r"\s+", " ", text)
    return text.strip()

# -----------------------------
# Cover Letter Template
# -----------------------------
TEMPLATE = """
Dear Hiring Manager,

I am excited to apply for the {job_title} position at {company_location}. 
With my experience in {skills}, I believe I am well-suited to contribute effectively to your team. 

In my previous projects, I have demonstrated expertise in {skills} and have successfully applied these skills in real-world scenarios.

I am eager to bring my skills and enthusiasm to {company_location} and help achieve your company's goals. 

Thank you for considering my application.

Sincerely,
{applicant_name}
"""

# -----------------------------
# Generate Cover Letter
# -----------------------------
def generate_cover_letter(applicant_name, job_title, company_location, resume_skills):
    """
    applicant_name: str
    job_title: str
    company_location: str
    resume_skills: list of skills
    """
    skills_str = ", ".join(resume_skills[:5]) if resume_skills else "relevant skills"
    cover_letter = TEMPLATE.format(
        job_title=job_title,
        company_location=company_location,
        skills=skills_str,
        applicant_name=applicant_name
    )
    return cover_letter

# -----------------------------
# Example usage
# -----------------------------
if __name__ == "__main__":
    applicant_name = "Aalap Dave"
    job_title = "Data Analyst"
    company_location = "Bangalore"
    resume_skills = ["Python", "SQL", "Tableau", "Excel"]

    letter = generate_cover_letter(applicant_name, job_title, company_location, resume_skills)
    print(letter)
