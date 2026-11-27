import streamlit as st
from pathlib import Path
from api_client import is_backend_alive, get_dashboard_stats

st.set_page_config(
    page_title="AI Academic Assistant",
    page_icon="🎓",
    layout="wide"
)

# Load CSS
css_file = Path("css/style.css")
if css_file.exists():
    st.markdown(f"<style>{css_file.read_text()}</style>", unsafe_allow_html=True)

# Fetch data with cached client
backend_connected = is_backend_alive()
stats = get_dashboard_stats()

# Sidebar Brand
st.sidebar.markdown("""
<div style="padding: 0.5rem 0 0.8rem 0;">
    <h2 style="margin:0; font-size: 1.4rem; color: #0F172A; font-weight:800;">🎓 AI Assistant</h2>
    <p style="margin:0; font-size: 0.85rem; color: #64748B;">Student Learning Workspace</p>
</div>
""", unsafe_allow_html=True)

if backend_connected:
    st.sidebar.markdown("""
    <div style="background:#ECFDF5; border:1px solid #A7F3D0; border-radius:10px; padding:0.6rem 0.8rem; margin-bottom:1rem;">
        <span style="color:#065F46; font-size:0.85rem; font-weight:700;">🟢 Backend Online</span>
        <div style="color:#047857; font-size:0.75rem;">FastAPI + SQLite Active</div>
    </div>
    """, unsafe_allow_html=True)
else:
    st.sidebar.markdown("""
    <div style="background:#FFFBEB; border:1px solid #FDE68A; border-radius:10px; padding:0.6rem 0.8rem; margin-bottom:1rem;">
        <span style="color:#92400E; font-size:0.85rem; font-weight:700;">🟡 Offline Demo</span>
        <div style="color:#B45309; font-size:0.75rem;">Local mock mode active</div>
    </div>
    """, unsafe_allow_html=True)

st.sidebar.divider()

# Hero Banner
st.markdown("""
<div class="hero-gradient-card">
    <h1>🎓 AI Academic Assistant</h1>
    <p>A document-grounded, intelligent study workspace. Ingest course materials, master challenging concepts with your AI Tutor, and take adaptive quizzes.</p>
</div>
""", unsafe_allow_html=True)

# Metrics Row
st.subheader("📊 Learning Analytics & Live Metrics")
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.markdown(f"""
    <div class="metric-card-indigo">
        <div class="metric-card-label">Uploaded Documents</div>
        <div class="metric-card-value">{stats['total_documents']}</div>
        <span class="metric-card-badge" style="background:#EEF2FF; color:#4F46E5;">Vault Active</span>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
    <div class="metric-card-emerald">
        <div class="metric-card-label">Quizzes Completed</div>
        <div class="metric-card-value">{stats['total_quizzes_completed']}</div>
        <span class="metric-card-badge" style="background:#ECFDF5; color:#059669;">Attempts Logged</span>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown(f"""
    <div class="metric-card-amber">
        <div class="metric-card-label">Average Mastery</div>
        <div class="metric-card-value">{stats['average_score_percentage']}%</div>
        <span class="metric-card-badge" style="background:#FFFBEB; color:#D97706;">Performance High</span>
    </div>
    """, unsafe_allow_html=True)

with col4:
    st.markdown(f"""
    <div class="metric-card-violet">
        <div class="metric-card-label">Quizzes Available</div>
        <div class="metric-card-value">{stats['total_quizzes_available']}</div>
        <span class="metric-card-badge" style="background:#F5F3FF; color:#7C3AED;">Ready to Practice</span>
    </div>
    """, unsafe_allow_html=True)

st.write("")
st.write("")

# Quick Access Learning Modules
st.subheader("🚀 Quick Access Learning Modules")
c1, c2, c3 = st.columns(3)

with c1:
    st.markdown("""
    <div class="feature-card-blue">
        <h3 style="color: #4338CA; margin-top:0;">📚 Document Vault</h3>
        <p style="color: #475569; min-height: 48px;">Upload lecture notes, textbooks, and problem sets. The backend parses and indexes your materials for AI retrieval.</p>
        <span class="badge-violet">FastAPI Upload Pipeline</span>
    </div>
    """, unsafe_allow_html=True)

with c2:
    st.markdown("""
    <div class="feature-card-purple">
        <h3 style="color: #7C3AED; margin-top:0;">🤖 AI Academic Tutor</h3>
        <p style="color: #475569; min-height: 48px;">Engage in document-grounded pedagogical dialogues with context-aware responses and guided practice.</p>
        <span class="badge-emerald">Grounded Learning</span>
    </div>
    """, unsafe_allow_html=True)

with c3:
    st.markdown("""
    <div class="feature-card-rose">
        <h3 style="color: #DB2777; margin-top:0;">📝 Adaptive Quizzes</h3>
        <p style="color: #475569; min-height: 48px;">Test your grasp with multiple-choice questions. Submissions are instantly graded with detailed answer keys.</p>
        <span class="badge-rose">Instant Feedback</span>
    </div>
    """, unsafe_allow_html=True)

st.divider()

# System Highlights
st.subheader("⚡ Live System Highlights")
a1, a2 = st.columns(2)

with a1:
    with st.container(border=True):
        st.markdown("🔗 **Live Backend Endpoint Status**")
        if backend_connected:
            st.markdown("✅ Connection: **Online** (`http://127.0.0.1:8000`)")
            st.caption("Swagger API Docs: http://127.0.0.1:8000/docs")
        else:
            st.markdown("⚠️ Connection: **Offline / Local Fallback**")
            st.caption("Start the server using `run_servers.bat`")

with a2:
    with st.container(border=True):
        st.markdown("🎯 **Student Learning Goal**")
        st.markdown("Goal: Complete 5 quizzes this week and maintain >85% score.")
        st.progress(stats['average_score_percentage'] / 100.0, text=f"{stats['average_score_percentage']}% Mastery")
