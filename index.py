import csv
from pathlib import Path

import streamlit as st

STUDENT_ID = "2022204025"
STUDENT_NAME = "이윤호"
DATA_DIR = Path(__file__).resolve().parent / "data"
TRUE_FALSE_FILE = DATA_DIR / "movie_quiz_true_false.csv"
SCORE_FILE = DATA_DIR / "movie_quiz_score.csv"
DEFAULT_USER = {"username": "moviefan", "password": "movie123!"}


def load_csv_questions(file_path):
    """Load questions from a CSV file and return a cleaned list."""
    if not file_path.exists():
        return []

    with file_path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        questions = []
        for row in reader:
            if not any((value or "").strip() for value in row.values()):
                continue
            questions.append(row)
        return questions


@st.cache_data(show_spinner=False)
def load_questions():
    """Load quiz questions from the two CSV files and cache the combined result."""
    true_false_questions = load_csv_questions(TRUE_FALSE_FILE)
    score_questions = load_csv_questions(SCORE_FILE)
    return true_false_questions + score_questions


@st.cache_data(show_spinner=False)
def build_result_message(score, total):
    """Create a result message based on the score."""
    ratio = score / total if total else 0
    if ratio >= 0.8:
        return "완벽한 영화 마니아네요! 오늘의 추천 영화도 바로 골라보세요."
    if ratio >= 0.5:
        return "좋아요! 영화 취향이 꽤 독특하네요. 더 많은 작품을 보고 싶어지겠어요."
    return "아직 영화 세계가 더 넓어요. 한 편 더 보고 다시 도전해 보세요."


def calculate_score(answers, questions):
    """Count how many answers match the correct options."""
    score = 0
    for index, question in enumerate(questions):
        user_answer = answers.get(index)
        if str(user_answer).strip() == str(question.get("answer", "")).strip():
            score += 1
    return score


def reset_quiz_state():
    st.session_state.current_question_index = 0
    st.session_state.answers = {}
    st.session_state.quiz_done = False


def show_login_page():
    st.subheader("로그인")
    username = st.text_input("아이디", key="username")
    password = st.text_input("비밀번호", type="password", key="password")

    if st.button("로그인"):
        if username == DEFAULT_USER["username"] and password == DEFAULT_USER["password"]:
            st.session_state.logged_in = True
            st.session_state.login_message = "로그인 성공! 영화 퀴즈를 시작해 보세요."
            st.rerun()
        else:
            st.session_state.logged_in = False
            st.session_state.login_message = "아이디 또는 비밀번호가 올바르지 않습니다."

    if "login_message" in st.session_state:
        if st.session_state.login_message.startswith("로그인 성공"):
            st.success(st.session_state.login_message)
        else:
            st.error(st.session_state.login_message)


def render_question(question, index, total):
    st.subheader(f"문제 {index + 1}/{total}")
    st.write(question.get("question", ""))

    quiz_type = question.get("quiz_type", "정답형")
    if quiz_type == "점수형":
        selected = st.radio(
            "점수를 선택해 주세요.",
            options=["1", "2", "3", "4", "5"],
            key=f"answer_{index}",
        )
    else:
        selected = st.radio(
            "정답을 선택해 주세요.",
            options=["O", "X"],
            key=f"answer_{index}",
        )

    if st.button("다음 문제"):
        st.session_state.answers[index] = selected
        if index + 1 >= total:
            st.session_state.quiz_done = True
        else:
            st.session_state.current_question_index += 1
        st.rerun()

    st.caption("캐시된 퀴즈 데이터를 사용해 불러오기를 빠르게 유지합니다.")


def show_quiz_page():
    questions = load_questions()
    if not questions:
        st.warning("퀴즈 데이터를 불러오지 못했습니다. 파일 경로를 확인해 주세요.")
        return

    if "current_question_index" not in st.session_state:
        reset_quiz_state()

    if st.session_state.quiz_done:
        answers = st.session_state.answers
        score = calculate_score(answers, questions)
        total = len(questions)
        st.success(f"퀴즈가 끝났습니다! 점수: {score}/{total}")
        st.write(build_result_message(score, total))

        if st.button("다시 시작"):
            reset_quiz_state()
            st.rerun()
        return

    index = st.session_state.current_question_index
    question = questions[index]
    render_question(question, index, len(questions))


def main():
    st.set_page_config(page_title="영화 취향 퀴즈", page_icon="🎬", layout="centered")
    st.title("🎬 영화 취향 퀴즈")
    st.write("이 앱은 영화 관련 질문을 CSV로 저장하고, 캐시를 활용해 빠르게 퀴즈를 풀 수 있도록 구성했습니다.")

    st.info(f"학번: {STUDENT_ID}\n이름: {STUDENT_NAME}")

    if "logged_in" not in st.session_state:
        st.session_state.logged_in = False

    if not st.session_state.logged_in:
        show_login_page()
    else:
        st.success("로그인되었습니다. 퀴즈를 시작해 보세요.")
        if st.button("로그아웃"):
            st.session_state.logged_in = False
            st.session_state.pop("login_message", None)
            st.rerun()
        show_quiz_page()


if __name__ == "__main__":
    main()
