def calculate_ats_score(resume_text, jd_text, matched_skills, total_jd_skills):
    """
    Calculates ATS score based on skill match percentage
    """

    if total_jd_skills == 0:
        return 0.0

    skill_match_score = (len(matched_skills) / total_jd_skills) * 100

    # Small boost if resume text length is decent
    length_bonus = min(len(resume_text.split()) / 500, 1) * 10

    ats_score = skill_match_score + length_bonus

    return round(min(ats_score, 100), 2)
