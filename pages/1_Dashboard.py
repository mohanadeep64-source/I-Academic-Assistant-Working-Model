import streamlit as st
from pathlib import Path
from api_client import get_dashboard_stats, get_documents, get_quiz_history

st.set_page_config(page_title="Dashboard - AI Academic Assistant", page_icon="📊", layout="wide")

css_file = Path("css/style.css")
if css_file.exists():
    st.markdown(f"<style>{css_file.read_text()}</style>", unsafe_allow_html=True)

stats = get_dashboard_stats()
docs = get_documents()
history = get_quiz_history()

# Header
st.markdown("""
<div class="hero-gradient-card" style="padding: 1.8rem 2rem;">
    <h1 style="font-size: 2.2rem;">📊 Student Performance Dashboard</h1>
    <p>Comprehensive overview of study metrics, completed assessments, and topic mastery.</p>
</div>
""", unsafe_allow_html=True)

# Metrics
c1, c2, c3, c4 = st.columns(4)
with c1:
    st.markdown(f"""
    <div class="metric-card-indigo">
        <div class="metric-card-label">Total Documents</div>
        <div class="metric-card-value">{stats['total_documents']}</div>
        <span class="metric-card-badge" style="background:#C7D2FE; color:#312E81;">Active Files</span>
    </div>
    """, unsafe_allow_html=True)

with c2:
    st.markdown(f"""
    <div class="metric-card-emerald">
        <div class="metric-card-label">Quizzes Completed</div>
        <div class="metric-card-value">{stats['total_quizzes_completed']}</div>
        <span class="metric-card-badge" style="background:#A7F3D0; color:#064E3B;">Attempts Logged</span>
    </div>
    """, unsafe_allow_html=True)

with c3:
    st.markdown(f"""
    <div class="metric-card-amber">
        <div class="metric-card-label">Average Mastery</div>
        <div class="metric-card-value">{stats['average_score_percentage']}%</div>
        <span class="metric-card-badge" style="background:#FDE68A; color:#78350F;">Top Tier</span>
    </div>
    """, unsafe_allow_html=True)

with c4:
    st.markdown(f"""
    <div class="metric-card-violet">
        <div class="metric-card-label">Study Streak</div>
        <div class="metric-card-value">5 Days</div>
        <span class="metric-card-badge" style="background:#E9D5FF; color:#581C87;">Active Learner</span>
    </div>
    """, unsafe_allow_html=True)

st.write("")
st.write("")

# Competency & Subject Breakdown
col_left, col_right = st.columns([3, 2], gap="medium")

with col_left:
    st.subheader("📈 Subject Competency Breakdown")
    with st.container(border=True):
        st.markdown("**Python Fundamentals**")
        st.progress(0.95, text="95% - Mastered")
        st.write("")
        st.markdown("**Data Structures & Algorithms**")
        st.progress(0.85, text="85% - Advanced")
        st.write("")
        st.markdown("**System Architecture & Databases**")
        st.progress(0.78, text="78% - Intermediate")

with col_right:
    st.subheader("🏆 Assessment Highlights")
    with st.container(border=True):
        st.markdown("🎯 **Top Scoring Quiz**")
        st.write("Python Basics Quiz — **100%**")
        st.divider()
        st.markdown("⏱️ **Average Quiz Duration**")
        st.write("3 minutes 40 seconds")

st.divider()

st.subheader("🕒 Recent Study Activity")
for h in history[:3]:
    with st.container(border=True):
        c1, c2, c3 = st.columns([3, 2, 2])
        with c1:
            st.markdown(f"📝 Quiz ID #{h.get('quiz_id', 1)}")
            st.caption(f"Student: `{h.get('student_id', 'student_1')}`")
        with c2:
            st.write(f"Score: **{h.get('score')}/{h.get('total_questions')}**")
            st.caption(f"Percentage: {h.get('percentage')}%")
        with c3:
            st.caption(f"Completed on: {h.get('attempted_at', 'Recently')}")
