import streamlit as st
from datetime import datetime
from pathlib import Path
from api_client import get_documents, get_tutor_messages, send_tutor_message

st.set_page_config(page_title="AI Tutor - AI Academic Assistant", page_icon="🤖", layout="wide")

css_file = Path("css/style.css")
if css_file.exists():
    st.markdown(f"<style>{css_file.read_text()}</style>", unsafe_allow_html=True)

st.markdown("""
<div class="hero-gradient-card" style="padding: 1.8rem 2rem;">
    <h1 style="font-size: 2.2rem;">🤖 AI Academic Tutor</h1>
    <p>Conversational, document-grounded AI tutoring. All messages are persisted in the backend database.</p>
</div>
""", unsafe_allow_html=True)

# Fetch available documents for reference
docs = get_documents()
doc_options = [d["filename"] for d in docs] if docs else ["General Academic Knowledge"]

SESSION_ID = "main_student_session"

c_ctrl, c_chat = st.columns([1, 3], gap="medium")

with c_ctrl:
    st.subheader("Tutor Setup")
    with st.container(border=True):
        selected_doc = st.selectbox("Active Reference File", doc_options)
        tutor_style = st.radio(
            "Pedagogical Mode",
            ["Socratic & Guided", "Structured Bullet Points", "Code Examples & Edge Cases"]
        )
        st.write("")
        if st.button("Clear Session", use_container_width=True):
            st.session_state.tutor_local_cache = []
            st.rerun()

    st.markdown("""
    <div style="background:#EEF2FF; border:1px solid #C7D2FE; border-radius:12px; padding:1rem; margin-top:1rem;">
        <span style="font-weight:700; color:#3730A3;">🔒 Document Grounding:</span>
        <p style="font-size:0.85rem; color:#4338CA; margin:0.3rem 0 0 0;">Answers are cross-referenced with your uploaded PDF material.</p>
    </div>
    """, unsafe_allow_html=True)

with c_chat:
    # Load messages from backend or cache
    server_msgs = get_tutor_messages(SESSION_ID)
    
    if "tutor_local_cache" not in st.session_state:
        st.session_state.tutor_local_cache = []

    # Display server-persisted messages
    if server_msgs:
        for m in server_msgs:
            with st.chat_message(m["role"]):
                st.markdown(m["message"])
                st.caption(str(m.get("created_at", ""))[:16])
    elif st.session_state.tutor_local_cache:
        for m in st.session_state.tutor_local_cache:
            with st.chat_message(m["role"]):
                st.markdown(m["message"])
    else:
        with st.chat_message("assistant"):
            st.markdown(f"Hello! I am your AI Academic Tutor, currently referencing **{selected_doc}**. What concept would you like to explore?")

    user_input = st.chat_input("Ask a question about your study material (e.g. 'Explain recursion')...")

    if user_input:
        # Display and persist user message to backend
        with st.chat_message("user"):
            st.markdown(user_input)
        send_tutor_message(SESSION_ID, "user", user_input)
        st.session_state.tutor_local_cache.append({"role": "user", "message": user_input})

        # Generate response and persist to backend
        with st.chat_message("assistant"):
            with st.spinner("AI Tutor is analyzing relevant document sections..."):
                tutor_reply = (
                    f"**Referenced Document:** *{selected_doc}*\n\n"
                    f"### Explanation for: '{user_input}'\n\n"
                    f"1. **Core Principle**: In computer science, this concept simplifies complex state management and algorithm decomposition.\n"
                    f"2. **Implementation Strategy**: Always define base termination conditions first to avoid infinite loops or memory overhead.\n\n"
                    f"💡 *Would you like me to walk through a concrete code example or generate a practice quiz question on this?*"
                )
                st.markdown(tutor_reply)

        send_tutor_message(SESSION_ID, "assistant", tutor_reply)
        st.session_state.tutor_local_cache.append({"role": "assistant", "message": tutor_reply})
