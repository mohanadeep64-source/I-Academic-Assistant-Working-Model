import streamlit as st
from pathlib import Path
from api_client import get_quiz_history

st.set_page_config(page_title="Quiz History - AI Academic Assistant", page_icon="📊", layout="wide")

css_file = Path("css/style.css")
if css_file.exists():
    st.markdown(f"<style>{css_file.read_text()}</style>", unsafe_allow_html=True)

st.markdown("""
<div class="hero-gradient-card" style="padding: 1.8rem 2rem;">
    <h1 style="font-size: 2.2rem;">📊 Assessment Performance History</h1>
    <p>Persistent record of all completed quiz attempts retrieved directly from the SQLite database.</p>
</div>
""", unsafe_allow_html=True)

# Fetch history directly from FastAPI backend
history = get_quiz_history()

# Summary Metrics
col1, col2, col3 = st.columns(3)
with col1:
    st.markdown(f"""
    <div class="metric-card-indigo">
        <div class="metric-card-label">Total Submissions</div>
        <div class="metric-card-value">{len(history)}</div>
        <span class="metric-card-badge" style="background:#C7D2FE; color:#312E81;">Database Logged</span>
    </div>
    """, unsafe_allow_html=True)

best_score = max([h["percentage"] for h in history]) if history else 0.0
with col2:
    st.markdown(f"""
    <div class="metric-card-emerald">
        <div class="metric-card-label">Personal Best</div>
        <div class="metric-card-value">{best_score}%</div>
        <span class="metric-card-badge" style="background:#A7F3D0; color:#064E3B;">Peak Result</span>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown(f"""
    <div class="metric-card-amber">
        <div class="metric-card-label">Latest Attempt</div>
        <div class="metric-card-value">{"Active" if history else "N/A"}</div>
        <span class="metric-card-badge" style="background:#FDE68A; color:#78350F;">Verified</span>
    </div>
    """, unsafe_allow_html=True)

st.write("")
st.write("")
st.subheader("📜 Submission Log Table")

if not history:
    st.info("No quiz attempts recorded yet. Start by taking a quiz in the Quizzes module!")
else:
    for h in history:
        with st.container(border=True):
            c1, c2, c3, c4 = st.columns([3, 2, 2, 2])
            with c1:
                st.markdown(f"📝 **Quiz #{h['quiz_id']}**")
                st.caption(f"Student: `{h['student_id']}`")
            with c2:
                st.write(f"Score: **{h['score']} / {h['total_questions']}**")
            with c3:
                badge_class = "badge-emerald" if h['percentage'] >= 80 else "badge-violet"
                st.markdown(f'<span class="{badge_class}">{h["percentage"]}% Score</span>', unsafe_allow_html=True)
            with c4:
                st.caption(f"📅 {str(h.get('attempted_at', ''))[:16]}")
