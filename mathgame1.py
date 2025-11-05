import streamlit as st
import random

# --- 1. 설정 및 초기화 ---
st.set_page_config(
    page_title="💧 들이 변환 퀴즈 테트리스",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# 테트리스 보드 크기 (간단화)
BOARD_WIDTH = 10
BOARD_HEIGHT = 20
INITIAL_INCORRECT_LIVES = 3

# 테트리스 블록 (간단화: 'Z' 블록만 사용)
TETROMINOES = {
    'Z': [(0, 4), (0, 5), (1, 5), (1, 6)]
}

# 들이 변환 퀴즈 생성 함수
def generate_quiz():
    """초등학교 3학년 수준의 들이 변환 퀴즈를 생성합니다."""
    # 유형 1: L -> mL 변환
    if random.choice([True, False]):
        L = random.randint(1, 9)
        question = f"**{L}L**는 몇 **mL** 인가요?"
        answer = str(L * 1000)
        answer_format = "숫자만"
    # 유형 2: L/mL 합산 (간단)
    else:
        L1 = random.randint(1, 3)
        mL1 = random.choice([100, 250, 500])
        mL2 = random.choice([100, 250, 500])
        # L1 L1mL + mL2mL = ? L ? mL
        
        total_mL = (L1 * 1000) + mL1 + mL2
        L_result = total_mL // 1000
        mL_result = total_mL % 1000
        
        question = f"**{L1}L {mL1}mL**와 **{mL2}mL**를 합하면 몇 **L** 몇 **mL** 인가요? (예: 2L 300mL)"
        answer = f"{L_result}L {mL_result}mL"
        answer_format = "X L Y mL 형식"

    return question, answer, answer_format

# 게임 상태 초기화
def initialize_game():
    st.session_state.game_board = [['⬜️' for _ in range(BOARD_WIDTH)] for _ in range(BOARD_HEIGHT)]
    st.session_state.current_score = 0
    st.session_state.incorrect_lives = INITIAL_INCORRECT_LIVES
    st.session_state.quiz_ready = True # 퀴즈를 풀어야 블록 배치가 가능
    st.session_state.quiz_data = generate_quiz()
    st.session_state.block_placed = False # 블록이 배치될 준비가 되었는지
    st.session_state.current_block = [] # 현재 활성 블록 좌표 (간단화)
    st.success("🎉 새로운 게임이 시작되었습니다! 문제를 풀어 블록을 배치하세요.")

# --- 2. 퀴즈 및 게임 로직 ---

def check_quiz_answer(user_input):
    """사용자 퀴즈 정답 확인 및 게임 상태 업데이트"""
    question, correct_answer, answer_format = st.session_state.quiz_data
    
    # 정답 일치 확인 (대소문자 무시 및 공백 제거)
    cleaned_input = user_input.replace(' ', '').lower()
    cleaned_correct = correct_answer.replace(' ', '').lower()
    
    if cleaned_input == cleaned_correct:
        st.session_state.quiz_ready = False  # 퀴즈 통과 -> 블록 배치 가능
        st.session_state.block_placed = True # 블록 배치 준비
        st.balloons()
        st.toast("✅ 정답입니다! 이제 블록을 배치할 수 있어요.")
        st.rerun() # UI 업데이트
        
    else:
        st.session_state.incorrect_lives -= 1
        st.session_state.current_score -= 1 # 오답 시 점수 감점
        
        if st.session_state.incorrect_lives <= 0:
            st.error(f"😭 오답! (남은 기회: 0) **3번 틀렸어요!** 게임 오버. 다시 시작합니다.")
            initialize_game()
        else:
            st.error(f"❌ 오답입니다! 다시 풀어보세요. (남은 기회: {st.session_state.incorrect_lives}번)")

# (간단화된) 블록 배치 및 보드 업데이트 로직
def place_and_clear_lines():
    """블록을 보드에 배치하고 줄을 지우는 함수 (간단화)"""
    if st.session_state.block_placed:
        # 1. 새 블록 생성 및 보드에 그리기
        st.session_state.current_block = TETROMINOES['Z']
        for r, c in st.session_state.current_block:
             if r < BOARD_HEIGHT and c < BOARD_WIDTH:
                # 보드 맨 위에 블록 배치 (색깔 블록)
                st.session_state.game_board[r][c] = '🟦' 

        # 2. 줄 지우기 로직 (간단화)
        new_board = []
        lines_cleared = 0
        for row in st.session_state.game_board:
            if '⬜️' in row:
                new_board.append(row)
            else:
                lines_cleared += 1
                
        # 지워진 줄만큼 맨 위에 빈 줄 추가
        for _ in range(lines_cleared):
            new_board.insert(0, ['⬜️' for _ in range(BOARD_WIDTH)])
        
        st.session_state.game_board = new_board
        st.session_state.current_score += lines_cleared * 100
        
        # 3. 다음 퀴즈 준비
        st.session_state.quiz_ready = True
        st.session_state.block_placed = False
        st.session_state.quiz_data = generate_quiz()
        
        if lines_cleared > 0:
            st.toast(f"✨ {lines_cleared}줄 지우기 성공! +{lines_cleared * 100}점 획득!")
            
        st.rerun() # UI 업데이트

# --- 3. Streamlit UI (사용자 인터페이스) ---

# 세션 상태가 없으면 초기화
if 'game_board' not in st.session_state:
    initialize_game()

# --- 제목 및 디자인 설정 ---
st.markdown("## 💧 3학년 들이 변환 퀴즈 테트리스")
st.markdown(
    """
    <style>
    .stApp {
        background-color: #f0f8ff; /* 연한 하늘색 배경 */
        font-family: 'Malgun Gothic', 'Nanum Gothic', sans-serif;
    }
    .board-cell {
        font-size: 1.5rem; 
        line-height: 1.0; 
        padding: 0px 1px;
    }
    .quiz-box {
        background-color: #fffacd; /* 레몬색 퀴즈 배경 */
        border-radius: 10px;
        padding: 20px;
        border: 3px solid #ffd700;
        margin-bottom: 20px;
    }
    </style>
    """,
    unsafe_allow_html=True
)

# --- 메인 레이아웃 (2단) ---
col1, col2 = st.columns([1, 1.5], gap="large")

with col1: # 퀴즈 및 상태 영역
    st.markdown("### 📝 **오늘의 들이 퀴즈**")
    st.progress(st.session_state.incorrect_lives / INITIAL_INCORRECT_LIVES, 
                text=f"❤️ 남은 기회: {st.session_state.incorrect_lives} / {INITIAL_INCORRECT_LIVES}")
    
    # 점수 표시
    st.metric("🏆 현재 점수", st.session_state.current_score)
    
    st.markdown("---")
    
    # 퀴즈 박스
    st.markdown('<div class="quiz-box">', unsafe_allow_html=True)
    
    question, correct_answer, answer_format = st.session_state.quiz_data
    st.markdown(f"#### **❓ 문제:** {question}")
    st.caption(f"💡 정답 형식: {answer_format}")
    
    if st.session_state.quiz_ready:
        # 퀴즈 입력 필드
        user_input = st.text_input("여기에 정답을 입력하세요.", key="user_answer_input")
        st.button("✅ 정답 제출!", on_click=check_quiz_answer, args=(user_input,))
    else:
        st.success("✅ 정답을 맞혔어요! 이제 블록을 배치하세요.")
        st.button("🧱 블록 배치 및 다음 문제", on_click=place_and_clear_lines)

    st.markdown('</div>', unsafe_allow_html=True)


with col2: # 게임 보드 영역
    st.markdown("### 🧱 **테트리스 보드** (퀴즈 정답 시 블록 배치)")

    # 게임 보드 출력
    board_output = ""
    for row in st.session_state.game_board:
        # 각 셀에 CSS 클래스를 적용하여 간격을 줄이고 크기를 키움
        board_output += "".join(f'<span class="board-cell">{cell}</span>' for cell in row)
        board_output += "<br>" # 다음 줄로 이동

    # HTML을 사용하여 보드를 렌더링
    st.markdown(f"<div>{board_output}</div>", unsafe_allow_html=True)
    
    st.markdown("---")
    
    # 초기화 버튼
    if st.button("🔄 게임 처음부터 다시 시작"):
        initialize_game()
        st.rerun()
