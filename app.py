import streamlit as st
import sqlite3
import PyPDF2
import plotly.graph_objects as go
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from io import BytesIO

# ================= PAGE CONFIG =================
st.set_page_config(page_title="Smart Resume ATS", layout="wide")

# ================= DATABASE =================
conn = sqlite3.connect("users.db", check_same_thread=False)
cur = conn.cursor()
cur.execute("""
CREATE TABLE IF NOT EXISTS users (
    username TEXT PRIMARY KEY,
    password TEXT
)
""")
conn.commit()

def add_user(username, password):
    cur.execute("INSERT INTO users VALUES (?, ?)", (username, password))
    conn.commit()

def validate_user(username, password):
    cur.execute(
        "SELECT * FROM users WHERE username=? AND password=?",
        (username, password)
    )
    return cur.fetchone()

# ================= RESUME PARSER =================
def extract_text_from_pdf(file):
    reader = PyPDF2.PdfReader(file)
    text = ""
    for page in reader.pages:
        if page.extract_text():
            text += page.extract_text()
    return text.lower()

# ================= SKILLS =================
JOB_SKILLS = {
    "Data Analyst": ["python", "sql", "excel", "power bi", "tableau", "pandas"],
    "Data Scientist": ["python", "machine learning", "numpy", "pandas", "tensorflow"],
    "Software Engineer": ["python", "java", "git", "sql"],
    "Business Analyst": ["excel", "sql", "power bi"]
}

MASTER_SKILLS = [
    "python","sql","excel","power bi","tableau","pandas","numpy",
    "machine learning","tensorflow","deep learning","nlp",
    "docker","aws","flask","fastapi","spark","hadoop",
    "mlops","git","api","ci/cd"
]

def extract_skills(text, skills):
    return list(set([s for s in skills if s in text]))

# ================= IMPROVED ATS SCORE =================
def calculate_ats_score(resume_text, jd_text, matched_skills, total_jd_skills):
    resume_words = set(resume_text.split())
    jd_words = set(jd_text.split())

    # Skill match (most important)
    skill_score = len(matched_skills) / max(total_jd_skills, 1)

    # Keyword overlap (softened)
    keyword_overlap = len(resume_words & jd_words)
    keyword_score = keyword_overlap / max(len(jd_words) * 0.4, 1)

    # Section bonus
    sections = ["experience", "projects", "skills", "education"]
    section_hits = sum(1 for s in sections if s in resume_text)
    section_score = section_hits / len(sections)

    # Resume length bonus
    word_count = len(resume_words)
    length_score = 1 if 350 <= word_count <= 900 else 0.7

    final_score = (
        0.50 * skill_score +
        0.25 * keyword_score +
        0.15 * section_score +
        0.10 * length_score
    ) * 100

    # Minimum score protection (real ATS behavior)
    if final_score < 35 and skill_score >= 0.4:
        final_score += 10

    return round(min(final_score, 95), 2)

# ================= AI BULLETS =================
def ai_bullets(missing, role):
    bullets = []
    for skill in missing:
        bullets.append(
            f"Developed hands-on projects using **{skill.title()}** aligned with {role} requirements."
        )
    if not bullets:
        bullets = [
            "Quantified achievements using metrics such as accuracy and efficiency.",
            "Optimized resume keywords to align closely with the Job Description.",
            "Strengthened project descriptions using action verbs and outcomes."
        ]
    return bullets[:3]

# ================= PDF GENERATOR =================
def generate_pdf(ats_results):
    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4

    pdf.setFont("Helvetica-Bold", 16)
    pdf.drawString(50, height - 50, "ATS Resume Screening Report")

    pdf.setFont("Helvetica", 12)
    y = height - 100

    for name, score, status in ats_results:
        pdf.drawString(50, y, f"Resume: {name}")
        pdf.drawString(280, y, f"ATS Score: {score}%")
        pdf.drawString(420, y, f"Status: {status}")
        y -= 25

        if y < 80:
            pdf.showPage()
            pdf.setFont("Helvetica", 12)
            y = height - 50

    pdf.save()
    buffer.seek(0)
    return buffer

# ================= SESSION =================
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

# ================= LOGIN =================
if not st.session_state.logged_in:
    st.title("🔐 Smart Resume ATS")

    tab1, tab2 = st.tabs(["Login", "Sign Up"])

    with tab1:
        u = st.text_input("Username")
        p = st.text_input("Password", type="password")
        if st.button("Login"):
            if validate_user(u, p):
                st.session_state.logged_in = True
                st.rerun()
            else:
                st.error("Invalid credentials")

    with tab2:
        su = st.text_input("New Username")
        sp = st.text_input("New Password", type="password")
        if st.button("Create Account"):
            try:
                add_user(su, sp)
                st.success("Account created. Please login.")
            except:
                st.error("Username already exists")

# ================= MAIN APP =================
else:
    st.title("📄 Smart Resume ATS Dashboard")

    if st.button("Logout"):
        st.session_state.logged_in = False
        st.rerun()

    job_role = st.selectbox("Job Role", list(JOB_SKILLS.keys()))
    resumes = st.file_uploader("Upload Resumes (PDF)", type=["pdf"], accept_multiple_files=True)
    jd_text = st.text_area("Paste Job Description", height=160)

    if st.button("🚀 Analyze Resume") and resumes and jd_text.strip():

        jd_text = jd_text.lower()
        jd_skills = extract_skills(jd_text, MASTER_SKILLS)

        ats_results = []

        for resume in resumes:
            st.divider()
            st.subheader(resume.name)

            resume_text = extract_text_from_pdf(resume)
            resume_skills = extract_skills(resume_text, JOB_SKILLS[job_role])

            matched = list(set(resume_skills) & set(jd_skills))
            missing = list(set(jd_skills) - set(resume_skills))

            ats = calculate_ats_score(resume_text, jd_text, matched, len(jd_skills))
            status = "Selected" if ats >= 60 else "Rejected"
            ats_results.append((resume.name, ats, status))

            fig = go.Figure(go.Indicator(
                mode="gauge+number",
                value=ats,
                number={"suffix": "%"},
                gauge={
                    "axis": {"range": [0, 100]},
                    "steps": [
                        {"range": [0, 40], "color": "#e74c3c"},
                        {"range": [40, 70], "color": "#f39c12"},
                        {"range": [70, 100], "color": "#2ecc71"},
                    ],
                }
            ))
            fig.update_layout(height=250)
            st.plotly_chart(fig, use_container_width=True)

            st.metric("Status", status)

            st.markdown("### 🤖 AI Resume Bullet Suggestions")
            for b in ai_bullets(missing, job_role):
                st.info(b)

        # ================= BAR GRAPH =================
        st.divider()
        st.subheader("📊 ATS Score Comparison")

        names = [r[0] for r in ats_results]
        scores = [r[1] for r in ats_results]
        colors = ["green" if s >= 60 else "red" for s in scores]

        bar_fig = go.Figure([go.Bar(x=names, y=scores, marker_color=colors)])
        bar_fig.update_layout(height=350, yaxis_title="ATS Score (%)")
        st.plotly_chart(bar_fig, use_container_width=True)

        # ================= PDF DOWNLOAD =================
        st.subheader("📄 Download ATS Result PDF")
        pdf_buffer = generate_pdf(ats_results)

        st.download_button(
            "⬇️ Download ATS Screening Report",
            data=pdf_buffer,
            file_name="ATS_Report.pdf",
            mime="application/pdf"
        )
