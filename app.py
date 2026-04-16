import streamlit as st
import random
import pandas as pd

st.set_page_config(page_title="정보융합학부 퀴즈 플랫폼", page_icon="📈", layout="wide")

# =====================================================================
# 1. 첫 화면 & 로그인 세션 초기화
# =====================================================================
st.title("전공 실력 점검 퀴즈")
st.write("### **학번:** 2022204039")
st.write("### **이름:** 임호균")
st.divider()

if 'logged_in' not in st.session_state:
    st.session_state['logged_in'] = False
if 'user_name' not in st.session_state:
    st.session_state['user_name'] = ""
if 'score_history' not in st.session_state:
    st.session_state['score_history'] = []
if 'current_quiz' not in st.session_state:
    st.session_state['current_quiz'] = None
if 'quiz_attempt' not in st.session_state:
    st.session_state['quiz_attempt'] = 0

# =====================================================================
# [상황 A] 로그인 화면
# =====================================================================
if not st.session_state['logged_in']:
    st.subheader("🔒 시스템 로그인")
    
    VALID_USER = "이모균" 
    VALID_PASS = "1234"

    user_id = st.text_input("사용자 이름", placeholder="이름을 입력하세요")
    user_pw = st.text_input("비밀번호", type="password", placeholder="비밀번호를 입력하세요")

    if st.button("로그인 진행"):
        if user_id == VALID_USER and user_pw == VALID_PASS:
            st.session_state['logged_in'] = True
            st.session_state['user_name'] = user_id 
            st.rerun()
        else:
            st.error("사용자 이름 또는 비밀번호가 일치하지 않습니다.")

# =====================================================================
# [상황 B] 로그인 성공 (메인 퀴즈 앱)
# =====================================================================
else:
    with st.sidebar:
        st.write(f"### 👤 {st.session_state['user_name']}님")
        st.write(f"📊 총 응시 횟수: {len(st.session_state['score_history'])}회")
        if st.button("로그아웃"):
            st.session_state['logged_in'] = False
            st.session_state['user_name'] = ""
            st.session_state['score_history'] = [] 
            st.session_state['current_quiz'] = None
            st.session_state['quiz_attempt'] = 0
            st.rerun()

    st.success(f"✅ 환영합니다, {st.session_state['user_name']}님! 실력 향상을 위한 맞춤형 퀴즈가 준비되었습니다.")

    # =====================================================================
    # 2. 문제 은행 로드
    # =====================================================================
    @st.cache_data
    def load_question_bank():
        return [
            {"id": "ml1", "q": "[ML] 다음 중 지도학습(Supervised Learning) 알고리즘이 아닌 것은?", "options": ["선형 회귀 (Linear Regression)", "의사결정 나무 (Decision Tree)", "K-평균 군집화 (K-Means)", "서포트 벡터 머신 (SVM)"], "ans": "K-평균 군집화 (K-Means)", "exp": "K-평균 군집화는 정답(Label)이 없는 데이터의 패턴을 찾는 대표적인 비지도학습(Unsupervised Learning) 알고리즘입니다."},
            {"id": "ml2", "q": "[ML] 과적합(Overfitting)을 방지하기 위한 기법으로 적절하지 않은 것은?", "options": ["데이터 증강(Data Augmentation)", "드롭아웃(Dropout)", "모델 복잡도 증가", "조기 종료(Early Stopping)"], "ans": "모델 복잡도 증가", "exp": "모델 복잡도를 증가시키면 훈련 데이터의 노이즈까지 학습하게 되어 과적합(Overfitting)될 위험이 오히려 커집니다."},
            {"id": "ml3", "q": "[ML] 경사하강법(Gradient Descent)은 손실 함수(Loss Function)의 값을 '최대화'하기 위해 사용된다.", "options": ["O", "X"], "ans": "X", "exp": "경사하강법은 오차를 나타내는 손실 함수의 값을 '최소화'하는 방향으로 가중치(파라미터)를 업데이트하는 최적화 알고리즘입니다."},
            {"id": "ml4", "q": "[ML] 다음 중 분류(Classification) 문제의 평가지표가 아닌 것은?", "options": ["정확도(Accuracy)", "정밀도(Precision)", "재현율(Recall)", "평균 제곱 오차(MSE)"], "ans": "평균 제곱 오차(MSE)", "exp": "평균 제곱 오차(MSE)는 연속적인 값을 예측하는 회귀(Regression) 모델을 평가할 때 사용하는 지표입니다."},
            {"id": "ml5", "q": "[ML] 랜덤 포레스트(Random Forest)는 여러 개의 (   )를 앙상블한 모델이다.", "options": ["신경망", "의사결정 나무", "서포트 벡터 머신", "K-최근접 이웃"], "ans": "의사결정 나무", "exp": "랜덤 포레스트는 숲(Forest)이라는 이름처럼 다수의 의사결정 나무(Decision Tree)를 생성하고 그 예측을 취합하는 앙상블 기법입니다."},
            {"id": "cv1", "q": "[CV] CNN에서 공간적 크기를 줄이고 주요 특징을 추출하는 계층은?", "options": ["Convolution Layer", "Pooling Layer", "Fully Connected Layer", "Activation Layer"], "ans": "Pooling Layer", "exp": "풀링(Pooling) 계층은 데이터의 공간적 크기를 축소하여 연산량을 줄이고, 주요 특징(Feature)을 강조하는 역할을 합니다."},
            {"id": "cv2", "q": "[CV] OpenCV에서 이미지를 읽어올 때 `cv2.imread()`의 기본 색상 공간 순서는?", "options": ["RGB", "BGR", "HSV", "Grayscale"], "ans": "BGR", "exp": "OpenCV는 전통적인 이유로 이미지를 읽어올 때 일반적인 RGB가 아닌 BGR(Blue, Green, Red) 순서로 픽셀 배열을 생성합니다."},
            {"id": "cv3", "q": "[CV] 다음 중 객체 탐지(Object Detection) 알고리즘이 아닌 것은?", "options": ["YOLO", "SSD", "Faster R-CNN", "K-Means"], "ans": "K-Means", "exp": "K-Means는 데이터 군집화 알고리즘이며, 나머지 YOLO, SSD, Faster R-CNN은 이미지 내 객체의 위치와 종류를 찾는 탐지 알고리즘입니다."},
            {"id": "cv4", "q": "[CV] 이미지에서 물체의 윤곽선을 찾기 위해 가장 널리 사용되는 알고리즘은?", "options": ["Canny Edge Detection", "Histogram Equalization", "Gaussian Blur", "Morphological Operations"], "ans": "Canny Edge Detection", "exp": "캐니 엣지 탐지(Canny Edge Detection)는 이미지 내 픽셀의 급격한 명암 변화(Gradient)를 계산하여 윤곽선을 부드럽고 정확하게 찾아내는 대표적 알고리즘입니다."},
            {"id": "cv5", "q": "[CV] YOLO는 'You Only Look Once'의 약자로, 객체 탐지 속도가 매우 빠르다.", "options": ["O", "X"], "ans": "O", "exp": "YOLO는 이미지를 여러 번 분석하지 않고 한 번의 네트워크 통과(One-stage)만으로 객체의 위치(Bbox)와 클래스를 동시에 예측하여 실시간 처리에 매우 강합니다."}
        ]

    question_bank = load_question_bank()

    if st.session_state['current_quiz'] is None:
        st.session_state['current_quiz'] = random.sample(question_bank, 5)

    current_questions = st.session_state['current_quiz']

    # =====================================================================
    # 3. 퀴즈 UI 및 빈 그래프 공간(Placeholder) 생성
    # =====================================================================
    col1, col2 = st.columns([7, 3])
    with col1:
        st.header("🎯 정보융합학부 실력 점검 모의고사")
    with col2:
        # 그래프가 그려질 위치만 미리 잡아둡니다. (st.empty)
        graph_placeholder = st.empty() 

    st.divider()

    # =====================================================================
    # 4. 퀴즈 입력 폼
    # =====================================================================
    with st.form("quiz_form"):
        user_answers = {}
        
        for i, q_data in enumerate(current_questions):
            st.write(f"### {i+1}. {q_data['q']} (5점)")
            ans_key = f"radio_{q_data['id']}_{st.session_state['quiz_attempt']}"
            user_answers[q_data['id']] = st.radio(f"보기 {i+1}", q_data['options'], index=None, key=ans_key, label_visibility="collapsed")
        
        st.write("### 6. [보너스] 다음 본인이 존경하는 인물은? (아무거나 선택해도 5점)")
        easter_egg_options = ["1. 이순신", "2. 세종대왕", "3. 빌게이츠", "4. 기타 (직접 입력)"]
        
        ans6_key = f"radio_bonus_{st.session_state['quiz_attempt']}"
        ans6 = st.radio("보기 6", easter_egg_options, index=None, key=ans6_key, label_visibility="collapsed")
        
        text6_key = f"text_bonus_{st.session_state['quiz_attempt']}"
        ans6_etc = st.text_input("4번 선택 시 존경하는 인물의 이름을 적어주세요:", key=text6_key)

        st.divider()
        submitted = st.form_submit_button("💯 제출하고 채점하기", type="primary")

    # =====================================================================
    # 5. 폼 제출 시 채점 로직
    # =====================================================================
    if submitted:
        score = 0
        is_easter_egg = False
        
        for q_data in current_questions:
            if user_answers[q_data['id']] == q_data['ans']:
                score += 5
                
        if ans6:  
            score += 5
            if ans6 == "4. 기타 (직접 입력)" and ans6_etc.replace(" ", "") == "박규동교수님":
                is_easter_egg = True
                score += 10000 
        # --- 점수 기록 ---
        st.session_state['score_history'].append(score)
        
        # --- 점수 출력 ---
        st.subheader("📊 채점 결과")
        if is_easter_egg:
            st.balloons()  
            st.success("🎉 [숨겨진 이스터에그 발견!] 교수님을 향한 무한한 존경심으로 **10,000점** 폭탄을 맞았습니다!")
            st.write(f"### 획득 점수: {score}점 🚀")
        else:
            st.write(f"### 획득 점수: {score}점 / 30점")
            
        # --- 해설창 기본 비활성화 (expanded=False) ---
        with st.expander("📝 제출된 답안 및 상세 해설 보기 (클릭하여 열기)", expanded=False):
            for i, q_data in enumerate(current_questions):
                u_ans = user_answers[q_data['id']]
                c_ans = q_data['ans']
                
                if u_ans == c_ans:
                    st.success(f"**Q{i+1}. 정답입니다!** (내 선택: {u_ans})")
                else:
                    display_ans = u_ans if u_ans else "선택 안 함"
                    st.error(f"**Q{i+1}. 틀렸습니다.** (내 선택: {display_ans} / 정답: {c_ans})")
                
                st.write(f"💡 **해설:** {q_data['exp']}")
                st.write("---") 
            
            if ans6:
                st.info(f"**Q6 (보너스).** 선택: {ans6}")
                if is_easter_egg:
                    st.write("💡 **해설:** 완벽한 선택입니다. A+를 향한 지름길입니다!")

        def reset_quiz_state():
            st.session_state['current_quiz'] = None
            st.session_state['quiz_attempt'] += 1 

        st.button("🔄 새로운 랜덤 문제로 다시 풀기", on_click=reset_quiz_state, type="primary")

    # =====================================================================
    # 6. 최종 그래프 렌더링 (채점이 완료된 후 실행됨)
    # =====================================================================
    with graph_placeholder.container():
        history = st.session_state['score_history']
        if history:
            st.write("📈 **나의 성장 그래프**")
            
            chart_data = pd.DataFrame({
                "회차": [f"{i+1}회차" for i in range(len(history))],
                "점수": history
            })
            
            # x축과 y축을 명시적으로 매핑
            if len(history) == 1:
                st.bar_chart(chart_data, x="회차", y="점수", height=150)
                st.caption("※ 2회차 응시부터 꺾은선 그래프가 나타납니다.")
            else:
                st.line_chart(chart_data, x="회차", y="점수", height=150)
        else:
            st.info("아직 응시 기록이 없습니다. 첫 퀴즈를 풀어보세요!")