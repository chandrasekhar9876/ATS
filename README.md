# Smart Resume ATS

A powerful AI-powered **Applicant Tracking System (ATS)** built with Streamlit that analyzes resumes against job descriptions.

## 🚀 Features

- 📄 Upload multiple PDF resumes for batch screening
- 📊 Visual ATS score gauge charts (Plotly)
- 🤖 AI-powered resume bullet suggestions
- 📈 Comparative bar chart for multiple candidates
- ⬇️ Downloadable ATS screening report (PDF)
- 🔐 User authentication (Login / Sign Up)
- 🎯 Job role-specific skill matching

## 🛠️ Tech Stack

- **Frontend**: Streamlit
- **PDF Parsing**: PyPDF2
- **Visualization**: Plotly
- **PDF Generation**: ReportLab
- **Database**: SQLite

## 📦 Installation

```bash
git clone https://github.com/chandrasekhar9876/ATS.git
cd ATS
pip install -r requirements.txt
streamlit run app.py
```

## 🌐 Live Demo

[![Open in Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://share.streamlit.io/chandrasekhar9876/ATS/main/app.py)

## 📁 Project Structure

```
ATS/
├── app.py              # Main Streamlit application
├── ats_score.py        # ATS scoring logic
├── auth_db.py          # Authentication & database
├── resume_parser.py    # PDF resume parser
├── skill_extractor.py  # Skill extraction module
├── requirements.txt    # Python dependencies
└── .streamlit/
    └── config.toml     # Streamlit configuration
```

## 🎯 Supported Job Roles

- Data Analyst
- Data Scientist
- Software Engineer
- Business Analyst
