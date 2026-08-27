import re

JOB_SKILLS = {
    "IT Sector": {
        "Data Analyst": [
            "python", "sql", "excel", "power bi", "tableau",
            "data analysis", "statistics"
        ],
        "Data Scientist": [
            "python", "machine learning", "deep learning",
            "pandas", "numpy"
        ]
    }
}

def get_job_category_skills(job_category, job_role):
    return JOB_SKILLS.get(job_category, {}).get(job_role, [])

def extract_skills(text, skills_list):
    text = text.lower()
    found = []
    for skill in skills_list:
        if re.search(rf"\b{re.escape(skill)}\b", text):
            found.append(skill)
    return found
