import json
import random
import streamlit as st

# Page Configuration (Browser Tab Title & Layout)
st.set_page_config(page_title="DevQuiz Pro", page_icon="🧠", layout="centered")

# Custom CSS for a sleek, modern card & button look
st.markdown(
    """
    <style>
    .stButton > button {
        width: 100%;
        border-radius: 10px;
        height: 3.2em;
        font-size: 16px;
        font-weight: 500;
        border: 1px solid #444;
        transition: all 0.2s ease;
    }
    .stButton > button:hover {
        border-color: #3B8ED0;
        color: #3B8ED0;
    }
    </style>
""",
    unsafe_allow_html=True,
)


# Load Questions (Cached so it loads fast)
@st.cache_data
def load_questions():
  with open("questions.json", "r") as file:
    return json.load(file)


all_questions = load_questions()

# Initialize Session State (Remembers player progress across clicks)
if "screen" not in st.session_state:
  st.session_state.screen = "start"
  st.session_state.questions = []
  st.session_state.q_index = 0
  st.session_state.score = 0
  st.session_state.answered = False
  st.session_state.selected_option = None
  st.session_state.shuffled_options = []


def start_quiz():
  st.session_state.questions = random.sample(
      all_questions, len(all_questions)
  )
  st.session_state.q_index = 0
  st.session_state.score = 0
  st.session_state.answered = False
  st.session_state.selected_option = None
  st.session_state.shuffled_options = random.sample(
      st.session_state.questions[0]["options"],
      len(st.session_state.questions[0]["options"]),
  )
  st.session_state.screen = "quiz"


def select_answer(option):
  if not st.session_state.answered:
    st.session_state.answered = True
    st.session_state.selected_option = option
    correct = st.session_state.questions[st.session_state.q_index]["answer"]
    if option == correct:
      st.session_state.score += 1


def next_question():
  st.session_state.q_index += 1
  if st.session_state.q_index < len(st.session_state.questions):
    st.session_state.answered = False
    st.session_state.selected_option = None
    opts = st.session_state.questions[st.session_state.q_index]["options"]
    st.session_state.shuffled_options = random.sample(opts, len(opts))
  else:
    st.session_state.screen = "result"


# --- SCREEN 1: START SCREEN ---
if st.session_state.screen == "start":
  st.markdown(
      "<h1 style='text-align: center;'>🧠 DevQuiz Pro</h1>",
      unsafe_allow_html=True,
  )
  st.markdown(
      f"<p style='text-align: center; color: gray;'>{len(all_questions)}"
      " Questions • Test Your Knowledge</p>",
      unsafe_allow_html=True,
  )
  st.write("")
  col1, col2, col3 = st.columns([1, 2, 1])
  with col2:
    st.button(
        "🚀 Start Quiz",
        on_click=start_quiz,
        type="primary",
        use_container_width=True,
    )

# --- SCREEN 2: QUIZ SCREEN ---
elif st.session_state.screen == "quiz":
  q_idx = st.session_state.q_index
  total_q = len(st.session_state.questions)
  q_data = st.session_state.questions[q_idx]

  # Top Bar: Question Counter & Score
  col1, col2 = st.columns(2)
  col1.markdown(f"**Question {q_idx + 1} of {total_q}**")
  col2.markdown(
      f"<div style='text-align: right; color: #3B8ED0;'><b>Score:"
      f" {st.session_state.score}</b></div>",
      unsafe_allow_html=True,
  )

  # Progress Bar
  st.progress((q_idx + 1) / total_q)
  st.write("")

  # Question Card
  with st.container(border=True):
    st.subheader(q_data["question"])
    st.write("")

    # Option Buttons
    for opt in st.session_state.shuffled_options:
      st.button(
          opt,
          key=f"q{q_idx}_{opt}",
          on_click=select_answer,
          args=(opt,),
          disabled=st.session_state.answered,
      )

  # Feedback & Next Button
  if st.session_state.answered:
    correct_ans = q_data["answer"]
    if st.session_state.selected_option == correct_ans:
      st.success(f"✅ Correct! **{correct_ans}**")
    else:
      st.error(f"❌ Wrong! The correct answer is **{correct_ans}**.")

    st.button(
        "Next Question ➡️" if q_idx + 1 < total_q else "See Final Score 🏆",
        on_click=next_question,
        type="primary",
    )

# --- SCREEN 3: RESULT SCREEN ---
elif st.session_state.screen == "result":
  st.balloons()
  st.markdown(
      "<h1 style='text-align: center;'>🎉 Quiz Completed!</h1>",
      unsafe_allow_html=True,
  )
  st.markdown(
      f"<h3 style='text-align: center;'>Your Final Score: {st.session_state.score}"
      f" / {len(st.session_state.questions)}</h3>",
      unsafe_allow_html=True,
  )
  st.write("")
  col1, col2, col3 = st.columns([1, 2, 1])
  with col2:
    st.button(
        "🔄 Play Again",
        on_click=start_quiz,
        type="primary",
        use_container_width=True,
    )
