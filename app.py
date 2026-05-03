import streamlit as st
import matplotlib.pyplot as plt
import base64
import os

# --- Internal Imports ---
from backend.agents import route_input
from backend.quiz import get_questions, calculate_score
from ai_quiz_generator import generate_ai_quiz
from backend.performance import evaluate_performance
from backend.progress import save_progress
from domain_guard import is_allowed

# ---------------- 1. UI CONFIGURATION ----------------
st.set_page_config(page_title="CloUnet AI Tutor", page_icon="☁️", layout="wide")

def set_bg(image_file):
    if os.path.exists(image_file):
        with open(image_file, "rb") as f:
            encoded = base64.b64encode(f.read()).decode()
        st.markdown(f"""
        <style>
        .stApp {{
            background-image: url("data:image/jpeg;base64,{encoded}");
            background-size: cover;
            background-attachment: fixed;
        }}
        [data-testid="stSidebar"] {{
            background-color: rgba(20, 20, 20, 0.95);
        }}
        .stButton>button {{
            width: 100%;
            border-radius: 8px;
            background-color: #1e88e5;
            color: white;
            font-weight: bold;
        }}
        /* Fix for radio button alignment */
        div[data-testid="stMarkdownContainer"] > p {{
            font-size: 1.1rem;
        }}
        </style>
        """, unsafe_allow_html=True)

# Ensure this path matches your assets folder
set_bg("assets/background.jpeg")

# ---------------- 2. SESSION STATE ----------------
state_defaults = {
    "messages": [],
    "quiz_mode": False,
    "quiz_data": [],
    "quiz_index": 0,
    "answers": [],
    "show_result": False,
    "current_topic": ""
}

for key, val in state_defaults.items():
    if key not in st.session_state:
        st.session_state[key] = val

# ---------------- 3. SIDEBAR TOOLS ----------------
with st.sidebar:
    st.title("☁️ CloUnet Bot")
    st.caption("Expert AI Tutor: Cloud & Networking")
    st.divider()

    # --- VOICE INPUT (Secure File Upload Method) ---
    st.subheader("🎤 Voice Assistant")
    voice_file = st.file_uploader("Upload Voice Query", type=["wav", "mp3", "m4a", "ogg"], label_visibility="collapsed")
    
    if voice_file is not None:
        if st.button("Process Voice Query ⚡"):
            with st.spinner("Analyzing your voice..."):
                res = route_input(file=voice_file, file_type="audio")
                st.session_state.messages.append({"role": "assistant", "content": res})
                st.rerun()

    st.divider()

    # --- FILE ANALYSIS ---
    st.subheader("📄 Smart Uploads")
    pdf_file = st.file_uploader("Upload Study PDF", type=["pdf"])
    if pdf_file and st.button("Explain PDF"):
        with st.spinner("Reading PDF..."):
            res = route_input(file=pdf_file, file_type="pdf")
            st.session_state.messages.append({"role": "assistant", "content": res})

    img_file = st.file_uploader("Upload Diagram", type=["jpg", "png", "jpeg"])
    if img_file and st.button("Analyze Image"):
        with st.spinner("Processing vision model..."):
            res = route_input(file=img_file, file_type="image")
            st.session_state.messages.append({"role": "assistant", "content": res})

    st.divider()

    # --- SMART QUIZ CENTER (No Mode Select) ---
    st.subheader("🧪 Quiz Center")
    topic_input = st.text_input("Enter Topic (e.g. OSPF Routing)")
    
    if st.button("Start Knowledge Test"):
        if topic_input:
            with st.spinner(f"Preparing  questions on {topic_input}..."):
                # 1. Clear any old widget states to ensure no pre-selection
                for key in list(st.session_state.keys()):
                    if key.startswith("quiz_q_"):
                        del st.session_state[key]
                
                # 2. Smart Logic: Check CSV first, then AI
                questions = get_questions(topic=topic_input, num_questions=20)
                if not questions or len(questions) < 3:
                    questions = generate_ai_quiz(topic_input, num_questions=20)
                
                if questions:
                    st.session_state.quiz_data = questions
                    st.session_state.quiz_mode = True
                    st.session_state.quiz_index = 0
                    st.session_state.answers = [None] * len(questions)
                    st.session_state.current_topic = topic_input
                    st.rerun()
                else:
                    st.error("Could not generate questions. Check API connection.")

# ---------------- 4. QUIZ PAGE ----------------
if st.session_state.quiz_mode:
    data = st.session_state.quiz_data
    idx = st.session_state.quiz_index
    
    st.title(f"Quiz: {st.session_state.current_topic}")
    st.progress((idx + 1) / len(data))
    
    st.write(f"### Question {idx + 1} of {len(data)}")
    st.info(data[idx]["question"])
    
    # index=None ensures no pre-selection
    # unique key includes topic to force refresh
    u_choice = st.radio(
        "Choose the correct answer:", 
        data[idx]["options"], 
        key=f"quiz_q_{idx}_{st.session_state.current_topic}",
        index=None 
    )
    st.session_state.answers[idx] = u_choice

    col1, _, col3 = st.columns([2, 5, 2])
    if col1.button("⬅️ Previous") and idx > 0:
        st.session_state.quiz_index -= 1
        st.rerun()
    
    button_label = "Submit 🏁" if idx == len(data)-1 else "Next ➡️"
    if col3.button(button_label):
        if idx < len(data) - 1:
            st.session_state.quiz_index += 1
            st.rerun()
        else:
            st.session_state.quiz_mode = False
            st.session_state.show_result = True
            st.rerun()
    st.stop()

# ---------------- 5. RESULT PAGE ----------------
if st.session_state.show_result:
    st.title("📊 Performance Analysis")
    
    score, total, details = calculate_score(st.session_state.answers, st.session_state.quiz_data)
    perf = evaluate_performance(score, total)
    save_progress(st.session_state.current_topic, score, total, perf['level'])

    c1, c2, c3 = st.columns(3)
    c1.metric("Correct", f"{score}/{total}")
    c2.metric("Accuracy", f"{perf['percentage']}%")
    c3.metric("Rank", perf['level'])

    st.success(perf['feedback'])

    # Score visualization
    fig, ax = plt.subplots(figsize=(8, 2))
    ax.barh(["Score"], [score], color="#4CAF50", label="Correct")
    ax.barh(["Score"], [total-score], left=[score], color="#FF5252", label="Incorrect")
    ax.set_xlim(0, total)
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, -0.5), ncol=2)
    st.pyplot(fig)

    with st.expander("Review Detailed Explanations"):
        for d in details:
            icon = "✅" if d['is_correct'] else "❌"
            st.write(f"**{icon} {d['question']}**")
            st.write(f"Your Answer: `{d['user_answer']}`")
            st.write(f"Correct: `{d['correct_answer']}`")
            st.caption(f"💡 {d.get('explanation', 'Refer to study guides for more details.')}")
            st.divider()

    if st.button("Return to Chat"):
        st.session_state.show_result = False
        st.rerun()
    st.stop()

# ---------------- 6. MAIN CHAT INTERFACE ----------------
st.title("💬 CloUnet Learning Hub")
st.write("---")

# Display conversation history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])

# Chat input logic
if prompt := st.chat_input("Ask about BGP, OSPF, Subnetting, or Cloud Architecture..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.write(prompt)

    with st.chat_message("assistant"):
        if is_allowed(prompt):
            with st.spinner("Thinking..."):
                ans = route_input(user_input=prompt)
        else:
            ans = "🔒 **Security Guard:** I specialize in Cloud Computing and Computer Networking. Please keep questions within these domains."
        
        st.write(ans)
        st.session_state.messages.append({"role": "assistant", "content": ans})