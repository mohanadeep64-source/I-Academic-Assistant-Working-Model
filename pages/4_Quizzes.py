import streamlit as st
from pathlib import Path
from api_client import get_quizzes, get_quiz_details, submit_quiz_attempt

st.set_page_config(page_title="Quizzes - AI Academic Assistant", page_icon="📝", layout="wide")

css_file = Path("css/style.css")
if css_file.exists():
    st.markdown(f"<style>{css_file.read_text()}</style>", unsafe_allow_html=True)

st.markdown("""
<div class="hero-gradient-card" style="padding: 1.8rem 2rem;">
    <h1 style="font-size: 2.2rem;">📝 Practice & Assessment Quizzes</h1>
    <p>Live multiple-choice quizzes retrieved directly from the FastAPI backend and evaluated in real time.</p>
</div>
""", unsafe_allow_html=True)

quizzes = get_quizzes()
quiz_map = {f"{q['title']} ({q['difficulty']})": q["id"] for q in quizzes}

c1, c2 = st.columns([2, 3])
with c1:
    selected_name = st.selectbox("Select Available Quiz", list(quiz_map.keys()))
    quiz_id = quiz_map[selected_name]

# Fetch full quiz details including questions
quiz_data = get_quiz_details(quiz_id)

if not quiz_data or "questions" not in quiz_data:
    st.error("Unable to load questions for this quiz from the backend.")
else:
    questions = quiz_data["questions"]

    with c2:
        st.markdown(f"""
        <div style="padding-top: 1.6rem;">
            <span class="badge-violet">{len(questions)} Questions</span>
            <span class="badge-emerald">Live SQLite Backend Grader</span>
        </div>
        """, unsafe_allow_html=True)

    st.divider()

    user_selected = {}

    with st.form(f"quiz_form_{quiz_id}"):
        for idx, q in enumerate(questions, 1):
            with st.container(border=True):
                st.markdown(f"**Question {idx}:** {q['question_text']}")
                
                # Options A, B, C, D
                opts = [
                    f"A) {q['option_a']}",
                    f"B) {q['option_b']}",
                    f"C) {q['option_c']}",
                    f"D) {q['option_d']}"
                ]
                
                choice = st.radio(
                    label=f"Options for Q{idx}",
                    options=opts,
                    key=f"q_{quiz_id}_{q['id']}",
                    index=None,
                    label_visibility="collapsed"
                )
                if choice:
                    user_selected[q["id"]] = choice[0] # 'A', 'B', 'C', or 'D'

        submit = st.form_submit_button("Submit Assessment to Backend", use_container_width=True)

    if submit:
        unanswered = [q["id"] for q in questions if q["id"] not in user_selected]
        if unanswered:
            st.warning(f"Please answer all {len(questions)} questions before submitting. ({len(unanswered)} unanswered)")
        else:
            with st.spinner("Grading answers via FastAPI backend endpoint..."):
                payload_answers = [{"question_id": q_id, "selected_option": opt} for q_id, opt in user_selected.items()]
                result = submit_quiz_attempt(quiz_id=quiz_id, answers=payload_answers)

                if result:
                    st.success(f"🎉 **Graded by Backend! Score: {result['score']}/{result['total_questions']} ({result['percentage']}%)**")

                    for idx, q in enumerate(questions, 1):
                        with st.container(border=True):
                            st.markdown(f"**Q{idx}: {q['question_text']}**")
                            st.write(f"- Your Selected Option: **{user_selected.get(q['id'])}**")
                            if q.get("explanation"):
                                st.caption(f"💡 Explanation: {q['explanation']}")
                else:
                    st.error("Failed to submit quiz attempt to backend.")
