import streamlit as st
import pandas as pd
import random
import json
import os
import hashlib
from datetime import datetime
try:
    from pypdf import PdfReader
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False

# ─────────────────────────────────────────
# 페이지 설정
# ─────────────────────────────────────────
st.set_page_config(
    page_title="영어 암기 스튜디오",
    page_icon="📖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─────────────────────────────────────────
# CSS
# ─────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@300;400;500;700&family=Space+Mono:wght@400;700&display=swap');
html, body, [class*="css"] { font-family: 'Noto Sans KR', sans-serif; }
.stApp { background: linear-gradient(135deg, #0d0d0d 0%, #1a1a2e 50%, #0d0d0d 100%); }
section[data-testid="stSidebar"] { background: #111111 !important; border-right: 1px solid #2a2a2a; }
section[data-testid="stSidebar"] * { color: #e0e0e0 !important; }
.main-header { font-family: 'Space Mono', monospace; font-size: 2rem; font-weight: 700; color: #f0f0f0; letter-spacing: -1px; margin-bottom: 4px; }
.sub-header { color: #888; font-size: 0.85rem; letter-spacing: 2px; text-transform: uppercase; margin-bottom: 24px; }
.card { background: #161616; border: 1px solid #2a2a2a; border-radius: 12px; padding: 24px; margin: 10px 0; }
.card-accent { border-left: 3px solid #6c63ff; }
.flashcard { background: linear-gradient(145deg, #1e1e2e, #16162a); border: 1px solid #3a3a5c; border-radius: 16px; padding: 50px 40px; text-align: center; min-height: 200px; display: flex; flex-direction: column; align-items: center; justify-content: center; box-shadow: 0 8px 32px rgba(108,99,255,0.15); margin: 16px 0; }
.flashcard-word { font-family: 'Space Mono', monospace; font-size: 2.2rem; font-weight: 700; color: #f0f0f0; margin-bottom: 10px; }
.flashcard-meaning { font-size: 1.2rem; color: #a0a0c0; margin-top: 14px; }
.flashcard-hint { font-size: 0.82rem; color: #555; margin-top: 20px; letter-spacing: 1px; }
.badge { display: inline-block; padding: 4px 12px; border-radius: 20px; font-size: 0.72rem; font-weight: 700; letter-spacing: 1px; text-transform: uppercase; }
.badge-purple { background: #2a2a4a; color: #6c63ff; border: 1px solid #3a3a6a; }
.badge-green  { background: #1a2e1a; color: #4caf50; border: 1px solid #2a4a2a; }
.badge-orange { background: #2e1a0d; color: #ff8c42; border: 1px solid #4a2a0d; }
.badge-red    { background: #2e1a1a; color: #ef5350; border: 1px solid #4a2a2a; }
.progress-bar-bg { background: #1a1a1a; border-radius: 8px; height: 8px; margin: 8px 0; overflow: hidden; }
.progress-bar-fill { background: linear-gradient(90deg, #6c63ff, #a855f7); height: 100%; border-radius: 8px; }
.result-correct { background: #1a2e1a; border: 1px solid #2a4a2a; border-radius: 10px; padding: 14px; color: #4caf50; font-weight: 700; text-align: center; font-size: 1.05rem; }
.result-wrong { background: #2e1a1a; border: 1px solid #4a2a2a; border-radius: 10px; padding: 14px; color: #ef5350; font-weight: 700; text-align: center; font-size: 1.05rem; }
.stat-box { background: #161616; border: 1px solid #2a2a2a; border-radius: 12px; padding: 18px; text-align: center; }
.stat-number { font-family: 'Space Mono', monospace; font-size: 1.9rem; font-weight: 700; color: #6c63ff; }
.stat-label { font-size: 0.78rem; color: #666; letter-spacing: 1px; text-transform: uppercase; margin-top: 4px; }
.login-box { background: #161616; border: 1px solid #3a3a5c; border-radius: 16px; padding: 40px; max-width: 400px; margin: 60px auto; text-align: center; }
.student-row { background: #161616; border: 1px solid #2a2a2a; border-radius: 8px; padding: 12px 16px; margin: 6px 0; display: flex; align-items: center; justify-content: space-between; }
.exam-question { background: #161616; border: 1px solid #2a2a2a; border-radius: 12px; padding: 24px; margin: 16px 0; line-height: 1.9; font-size: 1.1rem; color: #e0e0e0; }
h1,h2,h3,h4,p,label,.stMarkdown { color: #e0e0e0 !important; }
.stTextInput > div > div > input { background: #1a1a1a !important; color: #f0f0f0 !important; border: 1px solid #3a3a3a !important; border-radius: 8px !important; }
.stButton > button { background: linear-gradient(135deg, #6c63ff, #a855f7) !important; color: white !important; border: none !important; border-radius: 8px !important; font-family: 'Noto Sans KR', sans-serif !important; font-weight: 700 !important; }
hr { border-color: #2a2a2a !important; }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────
# 데이터 저장 경로 (로컬 JSON)
# ─────────────────────────────────────────
DATA_DIR = "data"
os.makedirs(DATA_DIR, exist_ok=True)
USERS_FILE    = f"{DATA_DIR}/users.json"
VOCAB_FILE    = f"{DATA_DIR}/vocab.json"
RESULTS_FILE  = f"{DATA_DIR}/results.json"
PASSAGES_FILE = f"{DATA_DIR}/passages.json"

def load_json(path, default):
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    return default

def save_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def hash_pw(pw):
    return hashlib.sha256(pw.encode()).hexdigest()

# ─────────────────────────────────────────
# 초기 관리자 계정
# ─────────────────────────────────────────
users = load_json(USERS_FILE, {})
if "admin" not in users:
    users["admin"] = {"password": hash_pw("admin1234"), "role": "teacher", "name": "선생님"}
    save_json(USERS_FILE, users)

# ─────────────────────────────────────────
# 샘플 데이터
# ─────────────────────────────────────────
SAMPLE_VOCAB = [
    {"word": "ambiguous",    "meaning": "모호한",       "example": "The instructions were ambiguous.",    "category": "수능"},
    {"word": "contemporary", "meaning": "현대의",       "example": "Contemporary art is fascinating.",    "category": "수능"},
    {"word": "inevitable",   "meaning": "불가피한",     "example": "Change is inevitable.",               "category": "수능"},
    {"word": "profound",     "meaning": "심오한",       "example": "It had a profound impact.",           "category": "내신"},
    {"word": "perseverance", "meaning": "인내",         "example": "Success requires perseverance.",      "category": "내신"},
    {"word": "eloquent",     "meaning": "웅변적인",     "example": "She gave an eloquent speech.",        "category": "모의고사"},
    {"word": "meticulous",   "meaning": "꼼꼼한",       "example": "He is meticulous about details.",     "category": "모의고사"},
    {"word": "alleviate",    "meaning": "완화하다",     "example": "This will alleviate the pain.",       "category": "수능"},
    {"word": "deteriorate",  "meaning": "악화되다",     "example": "Conditions began to deteriorate.",    "category": "수능"},
    {"word": "phenomenon",   "meaning": "현상",         "example": "It is a rare phenomenon.",            "category": "내신"},
]

SAMPLE_PASSAGES = [
    {
        "id": "p1",
        "title": "2024 수능 18번 유형",
        "category": "수능",
        "full_text": "The key to success is not talent but perseverance. Those who consistently put in effort over time will eventually surpass those who rely solely on natural ability. Meticulous planning and an eloquent presentation of ideas further distinguish great achievers.",
        "blanks": [
            {"word": "perseverance", "hint": "인내, 끈기"},
            {"word": "meticulous",   "hint": "꼼꼼한, 세심한"},
            {"word": "eloquent",     "hint": "웅변적인, 설득력 있는"},
        ]
    },
    {
        "id": "p2",
        "title": "고2 내신 교과서 Unit 3",
        "category": "내신",
        "full_text": "Climate change is an inevitable consequence of industrial development. Scientists have observed this profound phenomenon across the globe. However, with ambiguous policies and lack of cooperation, it has become increasingly difficult to alleviate its effects.",
        "blanks": [
            {"word": "inevitable", "hint": "불가피한"},
            {"word": "profound",   "hint": "심오한"},
            {"word": "phenomenon", "hint": "현상"},
            {"word": "alleviate",  "hint": "완화하다"},
        ]
    },
]

# ─────────────────────────────────────────
# 세션 초기화
# ─────────────────────────────────────────
defaults = {
    "logged_in": False, "username": "", "role": "", "user_name": "",
    "card_index": 0, "show_answer": False,
    "shuffled_vocab": [],
    "quiz_index": 0, "quiz_score": 0, "quiz_answered": False,
    "quiz_result": None, "quiz_choices": [],
    "exam_passage": None, "exam_answers": {}, "exam_submitted": False,
    "exam_score": None, "selected_category": "전체",
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

# ─────────────────────────────────────────
# 헬퍼
# ─────────────────────────────────────────
def get_vocab():
    data = load_json(VOCAB_FILE, SAMPLE_VOCAB)
    cat = st.session_state.get("selected_category", "전체")
    if cat != "전체":
        data = [v for v in data if v.get("category") == cat]
    return data

def get_passages():
    return load_json(PASSAGES_FILE, SAMPLE_PASSAGES)

def make_blanked_text(passage):
    text = passage["full_text"]
    blank_words = [b["word"] for b in passage["blanks"]]
    for w in blank_words:
        text = text.replace(w, f"**[{w.upper()}]**")
    return text

def make_quiz_text(passage, answers_so_far):
    text = passage["full_text"]
    for i, b in enumerate(passage["blanks"]):
        w = b["word"]
        ans = answers_so_far.get(str(i), "")
        display = f"__{ans}__" if ans else f"**( {i+1} )**"
        text = text.replace(w, display, 1)
    return text

# ─────────────────────────────────────────
# 로그인 화면
# ─────────────────────────────────────────
if not st.session_state.logged_in:
    st.markdown('<div class="main-header" style="text-align:center; margin-top:40px;">📖 영어 암기 스튜디오</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header" style="text-align:center;">English Memory Studio</div>', unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 1.2, 1])
    with col2:
        st.markdown('<div class="card" style="border: 1px solid #3a3a5c;">', unsafe_allow_html=True)
        st.markdown("#### 🔐 로그인")
        uid = st.text_input("아이디", placeholder="학생 ID 또는 admin")
        pw  = st.text_input("비밀번호", type="password", placeholder="비밀번호")
        if st.button("로그인", use_container_width=True):
            users = load_json(USERS_FILE, {})
            if uid in users and users[uid]["password"] == hash_pw(pw):
                st.session_state.logged_in = True
                st.session_state.username  = uid
                st.session_state.role      = users[uid]["role"]
                st.session_state.user_name = users[uid]["name"]
                st.rerun()
            else:
                st.error("아이디 또는 비밀번호가 틀렸습니다.")
        st.markdown('</div>', unsafe_allow_html=True)
        st.markdown('<p style="color:#444; font-size:0.8rem; text-align:center; margin-top:12px;">관리자: admin / admin1234</p>', unsafe_allow_html=True)
    st.stop()

# ─────────────────────────────────────────
# 사이드바 (로그인 후)
# ─────────────────────────────────────────
with st.sidebar:
    st.markdown(f"## 📖 암기 스튜디오")
    st.markdown(f'<p style="color:#888; font-size:0.85rem;">👤 {st.session_state.user_name} ({st.session_state.role})</p>', unsafe_allow_html=True)
    st.markdown("---")

    if st.session_state.role == "teacher":
        menu = st.radio("메뉴", [
            "🏠 홈", "📤 자료 업로드",
            "🃏 플래시카드", "✏️ 빈칸 퀴즈",
            "📝 본문 암기 시험", "📄 모의고사 지문",
            "📖 본문 변형문제", "🧪 모의고사 변형문제",
            "👥 학생 관리", "📊 성적 관리"
        ], label_visibility="collapsed")
    else:
        menu = st.radio("메뉴", [
            "🏠 홈", "🃏 플래시카드",
            "✏️ 빈칸 퀴즈", "📝 본문 암기 시험",
            "📄 모의고사 지문", "📖 본문 변형문제",
            "🧪 모의고사 변형문제", "📊 내 성적"
        ], label_visibility="collapsed")

    st.markdown("---")
    vocab = get_vocab()
    cats = list(set([v.get("category","") for v in load_json(VOCAB_FILE, SAMPLE_VOCAB)]))
    selected_cat = st.selectbox("📌 범위 선택", ["전체"] + cats)
    st.session_state.selected_category = selected_cat
    st.markdown("---")

    if st.button("🚪 로그아웃", use_container_width=True):
        for k in list(st.session_state.keys()):
            del st.session_state[k]
        st.rerun()

# ─────────────────────────────────────────
# 홈
# ─────────────────────────────────────────
if menu == "🏠 홈":
    st.markdown(f'<div class="main-header">안녕하세요, {st.session_state.user_name}님 👋</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">오늘도 열심히 공부해봐요</div>', unsafe_allow_html=True)

    vocab    = get_vocab()
    passages = get_passages()
    results  = load_json(RESULTS_FILE, {})
    my_results = results.get(st.session_state.username, [])

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown(f'<div class="stat-box"><div class="stat-number">{len(vocab)}</div><div class="stat-label">단어 수</div></div>', unsafe_allow_html=True)
    with col2:
        st.markdown(f'<div class="stat-box"><div class="stat-number">{len(passages)}</div><div class="stat-label">지문 수</div></div>', unsafe_allow_html=True)
    with col3:
        st.markdown(f'<div class="stat-box"><div class="stat-number">{len(my_results)}</div><div class="stat-label">응시 횟수</div></div>', unsafe_allow_html=True)
    with col4:
        avg = int(sum(r["score"] for r in my_results) / len(my_results)) if my_results else 0
        st.markdown(f'<div class="stat-box"><div class="stat-number">{avg}%</div><div class="stat-label">평균 점수</div></div>', unsafe_allow_html=True)

    if my_results:
        st.markdown("---")
        st.markdown("#### 📋 최근 시험 기록")
        df = pd.DataFrame(my_results[-5:])
        df = df[["date","passage_title","score","correct","total"]].rename(columns={
            "date":"날짜","passage_title":"지문","score":"점수(%)","correct":"정답","total":"전체"
        })
        st.dataframe(df[::-1], use_container_width=True, hide_index=True)

# ─────────────────────────────────────────
# 자료 업로드 (선생님만)
# ─────────────────────────────────────────
elif menu == "📤 자료 업로드" and st.session_state.role == "teacher":
    st.markdown("## 📤 자료 업로드")
    tab1, tab2 = st.tabs(["단어 업로드", "지문 업로드"])

    with tab1:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown("#### CSV 형식")
        st.code("word,meaning,example,category\nambiguous,모호한,The text was ambiguous.,수능", language="text")
        uploaded = st.file_uploader("CSV/Excel 업로드", type=["csv","xlsx"], key="vocab_up")
        if uploaded:
            try:
                df = pd.read_csv(uploaded) if uploaded.name.endswith(".csv") else pd.read_excel(uploaded)
                if "category" not in df.columns: df["category"] = "기본"
                if "example"  not in df.columns: df["example"]  = ""
                save_json(VOCAB_FILE, df.to_dict("records"))
                st.success(f"✅ {len(df)}개 단어 저장 완료!")
                st.dataframe(df.head(10), use_container_width=True, hide_index=True)
            except Exception as e:
                st.error(f"오류: {e}")
        st.markdown('</div>', unsafe_allow_html=True)

    with tab2:
        # ── API 키 설정 ──
        st.markdown('<div class="card" style="border:1px solid #3a3a5c;">', unsafe_allow_html=True)
        st.markdown("#### 🔑 Claude API 키 설정 (빈칸 자동 추출용)")
        api_key_input = st.text_input("API 키", value=st.session_state.get("api_key",""), type="password", placeholder="sk-ant-...")
        col_a, col_b = st.columns([1,3])
        with col_a:
            if st.button("저장"):
                st.session_state.api_key = api_key_input
                st.success("✅ API 키 저장됨")
        with col_b:
            if st.session_state.get("api_key",""):
                st.markdown('<span class="badge badge-green">🟢 API 연결됨</span>', unsafe_allow_html=True)
            else:
                st.markdown('<span class="badge badge-red">🔴 API 키 없음 — 수동 등록만 가능</span>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

        st.markdown("---")

        # ── PDF 업로드 ──
        st.markdown('<div class="card card-accent">', unsafe_allow_html=True)
        st.markdown("#### 📄 PDF로 지문 업로드")
        st.markdown('<p style="color:#888; font-size:0.85rem;">PDF를 올리면 텍스트를 자동 추출합니다. API 키가 있으면 빈칸 단어도 자동 추천해줘요.</p>', unsafe_allow_html=True)

        pdf_file = st.file_uploader("PDF 업로드", type=["pdf"], key="passage_pdf")
        if pdf_file:
            if not PDF_AVAILABLE:
                st.error("pypdf 라이브러리가 없습니다. requirements.txt 확인 후 재시작하세요.")
            else:
                reader = PdfReader(pdf_file)
                extracted = " ".join(page.extract_text() or "" for page in reader.pages).strip()
                if not extracted:
                    st.error("PDF에서 텍스트를 추출할 수 없습니다. 스캔 이미지 PDF는 지원되지 않습니다.")
                else:
                    st.success(f"✅ 텍스트 추출 완료 ({len(extracted)}자)")
                    st.text_area("추출된 본문 (수정 가능)", value=extracted, height=200, key="pdf_extracted_text")

                    # API 자동 추천
                    api_key = st.session_state.get("api_key", "")
                    if api_key:
                        if st.button("🤖 Claude로 빈칸 단어 자동 추천"):
                            with st.spinner("Claude가 분석 중..."):
                                try:
                                    import anthropic
                                    client = anthropic.Anthropic(api_key=api_key)
                                    prompt = f"""다음 영어 지문에서 수능/내신 시험에 나올 법한 핵심 단어 5~8개를 골라주세요.
반드시 JSON 배열 형식으로만 답하세요: [{{"word":"단어","hint":"한국어뜻"}}]

지문:
{extracted[:2000]}"""
                                    msg = client.messages.create(
                                        model="claude-haiku-4-5-20251001",
                                        max_tokens=500,
                                        messages=[{"role":"user","content":prompt}]
                                    )
                                    raw = msg.content[0].text.strip()
                                    import re
                                    match = re.search(r'\[.*\]', raw, re.DOTALL)
                                    if match:
                                        suggested = json.loads(match.group())
                                        blanks_text = "\n".join(f"{b['word']},{b['hint']}" for b in suggested)
                                        st.session_state.pdf_blanks_suggested = blanks_text
                                        st.success(f"✅ {len(suggested)}개 단어 추천 완료!")
                                except Exception as e:
                                    st.error(f"API 오류: {e}")
                    else:
                        st.info("💡 API 키를 입력하면 빈칸 단어를 자동으로 추천받을 수 있어요.")

        st.markdown('</div>', unsafe_allow_html=True)

        st.markdown("---")

        # ── 지문 직접 등록 / PDF 결과로 저장 ──
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown("#### ✏️ 지문 등록 (직접 입력 또는 PDF 추출 결과 사용)")
        with st.form("passage_form"):
            p_id    = st.text_input("지문 ID (영문, 예: p3)")
            p_title = st.text_input("제목 (예: 2024 수능 29번)")
            p_cat   = st.selectbox("범위", ["수능","내신","모의고사"])
            default_text = st.session_state.get("pdf_extracted_text", "")
            p_text  = st.text_area("본문 전체", value=default_text, height=150)
            default_blanks = st.session_state.get("pdf_blanks_suggested", "")
            p_blanks_raw = st.text_area("빈칸 단어 (한 줄에 하나: word,힌트)", value=default_blanks, height=100,
                                        placeholder="perseverance,인내\nmeticulous,꼼꼼한")
            submitted = st.form_submit_button("💾 지문 저장")
            if submitted and p_id and p_text and p_blanks_raw:
                blanks = []
                for line in p_blanks_raw.strip().split("\n"):
                    parts = line.split(",", 1)
                    blanks.append({"word": parts[0].strip(), "hint": parts[1].strip() if len(parts)>1 else ""})
                passages = get_passages()
                passages = [p for p in passages if p["id"] != p_id]
                passages.append({"id":p_id,"title":p_title,"category":p_cat,"full_text":p_text,"blanks":blanks})
                save_json(PASSAGES_FILE, passages)
                st.session_state.pop("pdf_extracted_text", None)
                st.session_state.pop("pdf_blanks_suggested", None)
                st.success(f"✅ '{p_title}' 저장 완료!")
        st.markdown('</div>', unsafe_allow_html=True)

# ─────────────────────────────────────────
# 플래시카드
# ─────────────────────────────────────────
elif menu == "🃏 플래시카드":
    vocab = get_vocab()
    st.markdown("## 🃏 플래시카드")
    if not vocab:
        st.warning("단어 데이터가 없습니다.")
    else:
        if not st.session_state.shuffled_vocab or len(st.session_state.shuffled_vocab) != len(vocab):
            st.session_state.shuffled_vocab = vocab.copy()
            random.shuffle(st.session_state.shuffled_vocab)

        idx  = st.session_state.card_index % len(st.session_state.shuffled_vocab)
        card = st.session_state.shuffled_vocab[idx]
        progress = (idx + 1) / len(vocab)
        st.markdown(f'<div class="progress-bar-bg"><div class="progress-bar-fill" style="width:{progress*100:.1f}%"></div></div>', unsafe_allow_html=True)
        st.markdown(f'<p style="color:#555; font-size:0.82rem; text-align:right;">{idx+1} / {len(vocab)}</p>', unsafe_allow_html=True)

        cat_badge = f'<span class="badge badge-purple">{card.get("category","")}</span>'
        if not st.session_state.show_answer:
            st.markdown(f'<div class="flashcard">{cat_badge}<div class="flashcard-word">{card["word"]}</div><div class="flashcard-hint">▼ 뜻 보기를 눌러 확인</div></div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="flashcard">{cat_badge}<div class="flashcard-word">{card["word"]}</div><div class="flashcard-meaning">🇰🇷 {card["meaning"]}</div><div class="flashcard-hint">{card.get("example","")}</div></div>', unsafe_allow_html=True)

        c1, c2, c3, c4 = st.columns(4)
        with c1:
            if st.button("◀ 이전"):
                st.session_state.card_index = max(0, st.session_state.card_index - 1)
                st.session_state.show_answer = False; st.rerun()
        with c2:
            if st.button("🙈 숨기기" if st.session_state.show_answer else "👁 뜻 보기"):
                st.session_state.show_answer = not st.session_state.show_answer; st.rerun()
        with c3:
            if st.button("다음 ▶"):
                st.session_state.card_index += 1
                st.session_state.show_answer = False; st.rerun()
        with c4:
            if st.button("🔀 셔플"):
                random.shuffle(st.session_state.shuffled_vocab)
                st.session_state.card_index = 0
                st.session_state.show_answer = False; st.rerun()

# ─────────────────────────────────────────
# 빈칸 퀴즈
# ─────────────────────────────────────────
elif menu == "✏️ 빈칸 퀴즈":
    vocab = get_vocab()
    st.markdown("## ✏️ 빈칸 퀴즈")
    if len(vocab) < 4:
        st.warning("최소 4개 이상의 단어가 필요합니다.")
    else:
        if not st.session_state.quiz_choices or st.session_state.quiz_index >= len(vocab):
            st.session_state.quiz_index = 0; st.session_state.quiz_score = 0
            shuffled = vocab.copy(); random.shuffle(shuffled)
            st.session_state.shuffled_vocab = shuffled
            st.session_state.quiz_answered = False; st.session_state.quiz_result = None

        if st.session_state.quiz_index >= len(vocab):
            score = st.session_state.quiz_score; total = len(vocab)
            pct   = int(score / total * 100)
            st.markdown(f'<div class="flashcard"><div class="flashcard-word">🎯 {score} / {total}</div><div class="flashcard-meaning">정답률 {pct}%</div><div class="flashcard-hint">{"완벽해요! 🔥" if pct==100 else "잘 했어요! 💪" if pct>=70 else "다시 도전! 📚"}</div></div>', unsafe_allow_html=True)
            if st.button("🔄 다시 시작"):
                st.session_state.quiz_index = 0; st.session_state.quiz_score = 0
                st.session_state.quiz_answered = False; st.session_state.quiz_result = None
                st.session_state.quiz_choices = []; st.rerun()
        else:
            idx  = st.session_state.quiz_index
            card = st.session_state.shuffled_vocab[idx]
            progress = idx / len(vocab)
            st.markdown(f'<div class="progress-bar-bg"><div class="progress-bar-fill" style="width:{progress*100:.1f}%"></div></div>', unsafe_allow_html=True)
            st.markdown(f'<p style="color:#555; font-size:0.82rem; text-align:right;">{idx+1} / {len(vocab)}</p>', unsafe_allow_html=True)

            if not st.session_state.quiz_choices:
                wrong = [v["word"] for v in vocab if v["word"] != card["word"]]
                choices = random.sample(wrong, min(3, len(wrong))) + [card["word"]]
                random.shuffle(choices); st.session_state.quiz_choices = choices

            example = card.get("example", f"This word means '{card['meaning']}'.")
            q_text  = example.replace(card["word"], "______")
            st.markdown(f'<div class="exam-question"><span class="badge badge-purple">{card.get("category","")}</span><br><br>{q_text}</div>', unsafe_allow_html=True)
            st.markdown(f"**뜻 힌트:** {card['meaning']}")

            if not st.session_state.quiz_answered:
                cols = st.columns(2)
                for i, choice in enumerate(st.session_state.quiz_choices):
                    with cols[i % 2]:
                        if st.button(f"  {choice}  ", key=f"c_{i}"):
                            st.session_state.quiz_answered = True
                            st.session_state.quiz_result = "correct" if choice == card["word"] else "wrong"
                            if choice == card["word"]: st.session_state.quiz_score += 1
                            st.rerun()
            else:
                if st.session_state.quiz_result == "correct":
                    st.markdown('<div class="result-correct">✅ 정답!</div>', unsafe_allow_html=True)
                else:
                    st.markdown(f'<div class="result-wrong">❌ 오답 — 정답: <strong>{card["word"]}</strong></div>', unsafe_allow_html=True)
                if st.button("다음 ▶"):
                    st.session_state.quiz_index += 1
                    st.session_state.quiz_answered = False; st.session_state.quiz_result = None
                    st.session_state.quiz_choices = []; st.rerun()

# ─────────────────────────────────────────
# 본문 암기 시험
# ─────────────────────────────────────────
elif menu == "📝 본문 암기 시험":
    st.markdown("## 📝 본문 암기 시험")
    passages = get_passages()

    if not st.session_state.exam_passage:
        st.markdown("#### 시험 볼 지문을 선택하세요")
        for p in passages:
            cat_class = "badge-purple" if p["category"]=="수능" else "badge-green" if p["category"]=="내신" else "badge-orange"
            col1, col2 = st.columns([4,1])
            with col1:
                st.markdown(f'<div class="card card-accent"><span class="badge {cat_class}">{p["category"]}</span> &nbsp; <strong style="color:#f0f0f0">{p["title"]}</strong><br><span style="color:#666; font-size:0.85rem;">빈칸 {len(p["blanks"])}개</span></div>', unsafe_allow_html=True)
            with col2:
                st.markdown("<br>", unsafe_allow_html=True)
                if st.button("시작 ▶", key=f"start_{p['id']}"):
                    st.session_state.exam_passage   = p
                    st.session_state.exam_answers   = {}
                    st.session_state.exam_submitted = False
                    st.session_state.exam_score     = None
                    st.rerun()
    else:
        p = st.session_state.exam_passage
        st.markdown(f"#### 📄 {p['title']}")
        st.markdown(f'<span class="badge badge-purple">{p["category"]}</span>', unsafe_allow_html=True)
        st.markdown("---")

        if not st.session_state.exam_submitted:
            # 본문 표시 (빈칸 번호로)
            display_text = p["full_text"]
            for i, b in enumerate(p["blanks"]):
                display_text = display_text.replace(b["word"], f"**( {i+1} )**", 1)
            st.markdown(f'<div class="exam-question">{display_text}</div>', unsafe_allow_html=True)
            st.markdown("---")
            st.markdown("#### ✏️ 빈칸 채우기")

            with st.form("exam_form"):
                answers = {}
                cols = st.columns(2)
                for i, b in enumerate(p["blanks"]):
                    with cols[i % 2]:
                        ans = st.text_input(f"( {i+1} ) 힌트: {b['hint']}", key=f"exam_{i}", placeholder="영어 단어 입력")
                        answers[str(i)] = ans.strip().lower()
                if st.form_submit_button("✅ 제출하기", use_container_width=True):
                    correct = sum(1 for i, b in enumerate(p["blanks"]) if answers.get(str(i),"") == b["word"].lower())
                    total   = len(p["blanks"])
                    score   = int(correct / total * 100)

                    # 결과 저장
                    results = load_json(RESULTS_FILE, {})
                    uid = st.session_state.username
                    if uid not in results: results[uid] = []
                    results[uid].append({
                        "date":          datetime.now().strftime("%Y-%m-%d %H:%M"),
                        "passage_id":    p["id"],
                        "passage_title": p["title"],
                        "score":         score,
                        "correct":       correct,
                        "total":         total,
                        "answers":       answers,
                    })
                    save_json(RESULTS_FILE, results)
                    st.session_state.exam_submitted = True
                    st.session_state.exam_score     = {"score": score, "correct": correct, "total": total, "answers": answers}
                    st.rerun()
        else:
            sc = st.session_state.exam_score
            pct = sc["score"]
            emoji = "🔥" if pct==100 else "💪" if pct>=70 else "📚"
            st.markdown(f'<div class="flashcard"><div class="flashcard-word">{emoji} {sc["correct"]} / {sc["total"]}</div><div class="flashcard-meaning">점수: {pct}점</div><div class="flashcard-hint">{"완벽 암기!" if pct==100 else "잘 했어요!" if pct>=70 else "한 번 더 복습해봐요"}</div></div>', unsafe_allow_html=True)

            st.markdown("#### 채점 결과")
            for i, b in enumerate(p["blanks"]):
                user_ans = sc["answers"].get(str(i), "")
                ok = user_ans == b["word"].lower()
                icon = "✅" if ok else "❌"
                color = "#4caf50" if ok else "#ef5350"
                st.markdown(f'<p style="color:{color};">{icon} ( {i+1} ) 정답: <strong>{b["word"]}</strong> / 내 답: {user_ans or "(미입력)"}</p>', unsafe_allow_html=True)

            col1, col2 = st.columns(2)
            with col1:
                if st.button("🔄 다시 풀기"):
                    st.session_state.exam_submitted = False
                    st.session_state.exam_answers   = {}
                    st.session_state.exam_score     = None; st.rerun()
            with col2:
                if st.button("📋 지문 목록으로"):
                    st.session_state.exam_passage = None; st.rerun()

# ─────────────────────────────────────────
# 학생 관리 (선생님만)
# ─────────────────────────────────────────
elif menu == "👥 학생 관리" and st.session_state.role == "teacher":
    st.markdown("## 👥 학생 관리")
    users = load_json(USERS_FILE, {})
    students = {k: v for k, v in users.items() if v["role"] == "student"}

    # 학생 추가
    st.markdown('<div class="card card-accent">', unsafe_allow_html=True)
    st.markdown("#### ➕ 학생 계정 추가")
    with st.form("add_student"):
        c1, c2, c3 = st.columns(3)
        with c1: new_id   = st.text_input("아이디 (영문)", placeholder="student01")
        with c2: new_name = st.text_input("이름", placeholder="홍길동")
        with c3: new_pw   = st.text_input("비밀번호", placeholder="pass1234")
        if st.form_submit_button("추가"):
            if new_id and new_name and new_pw:
                if new_id in users:
                    st.error("이미 존재하는 아이디입니다.")
                else:
                    users[new_id] = {"password": hash_pw(new_pw), "role": "student", "name": new_name}
                    save_json(USERS_FILE, users)
                    st.success(f"✅ {new_name} 학생 추가 완료!"); st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)

    # CSV 일괄 등록
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown("#### 📤 CSV 일괄 등록")
    st.code("id,name,password\nstudent01,홍길동,pass1234\nstudent02,김영희,pass5678", language="text")
    bulk_file = st.file_uploader("CSV 업로드", type=["csv"], key="bulk_student")
    if bulk_file:
        df = pd.read_csv(bulk_file)
        added = 0
        for _, row in df.iterrows():
            uid = str(row["id"])
            if uid not in users:
                users[uid] = {"password": hash_pw(str(row["password"])), "role": "student", "name": str(row["name"])}
                added += 1
        save_json(USERS_FILE, users)
        st.success(f"✅ {added}명 추가 완료!")
        st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)

    # 학생 목록
    st.markdown(f"#### 📋 학생 목록 ({len(students)}명)")
    results = load_json(RESULTS_FILE, {})
    for uid, info in students.items():
        my_res = results.get(uid, [])
        avg    = int(sum(r["score"] for r in my_res) / len(my_res)) if my_res else 0
        col1, col2, col3, col4 = st.columns([2, 2, 1, 1])
        with col1: st.markdown(f'<p style="color:#e0e0e0; margin:8px 0;"><strong>{info["name"]}</strong> <span style="color:#555;">@{uid}</span></p>', unsafe_allow_html=True)
        with col2: st.markdown(f'<p style="color:#888; margin:8px 0;">응시 {len(my_res)}회 · 평균 {avg}점</p>', unsafe_allow_html=True)
        with col3: st.markdown(f'<span class="badge badge-green">학생</span>', unsafe_allow_html=True)
        with col4:
            if st.button("삭제", key=f"del_{uid}"):
                del users[uid]; save_json(USERS_FILE, users); st.rerun()
        st.markdown('<hr style="margin:4px 0; border-color:#1e1e1e;">', unsafe_allow_html=True)

# ─────────────────────────────────────────
# 성적 관리 (선생님)
# ─────────────────────────────────────────
elif menu == "📊 성적 관리" and st.session_state.role == "teacher":
    st.markdown("## 📊 성적 관리")
    users   = load_json(USERS_FILE, {})
    results = load_json(RESULTS_FILE, {})
    students = {k: v for k, v in users.items() if v["role"] == "student"}

    # 전체 요약
    all_rows = []
    for uid, rlist in results.items():
        if uid not in students: continue
        name = students[uid]["name"]
        for r in rlist:
            all_rows.append({"이름": name, "아이디": uid, "날짜": r["date"],
                             "지문": r["passage_title"], "점수(%)": r["score"],
                             "정답": r["correct"], "전체": r["total"]})

    if all_rows:
        df_all = pd.DataFrame(all_rows)

        # 지문별 필터
        passages = get_passages()
        p_titles = ["전체"] + [p["title"] for p in passages]
        sel_p    = st.selectbox("지문 필터", p_titles)
        if sel_p != "전체":
            df_all = df_all[df_all["지문"] == sel_p]

        st.dataframe(df_all.sort_values("날짜", ascending=False), use_container_width=True, hide_index=True)

        # 학생별 평균
        st.markdown("---")
        st.markdown("#### 학생별 평균 점수")
        summary = df_all.groupby("이름")["점수(%)"].agg(["mean","count"]).reset_index()
        summary.columns = ["이름","평균점수","응시횟수"]
        summary["평균점수"] = summary["평균점수"].round(1)
        summary = summary.sort_values("평균점수", ascending=False)

        for _, row in summary.iterrows():
            pct   = row["평균점수"]
            color = "#4caf50" if pct>=80 else "#ff8c42" if pct>=60 else "#ef5350"
            st.markdown(f'<div style="margin:6px 0;"><span style="color:#e0e0e0; min-width:100px; display:inline-block;">{row["이름"]}</span><span style="color:{color}; font-family:Space Mono; font-weight:700; margin:0 12px;">{pct}점</span><span style="color:#555; font-size:0.82rem;">{int(row["응시횟수"])}회 응시</span></div>', unsafe_allow_html=True)
            st.markdown(f'<div class="progress-bar-bg"><div class="progress-bar-fill" style="width:{pct}%; background:linear-gradient(90deg,{color},{color}99);"></div></div>', unsafe_allow_html=True)

        # 엑셀 다운로드
        st.markdown("---")
        csv = df_all.to_csv(index=False, encoding="utf-8-sig")
        st.download_button("📥 성적 CSV 다운로드", csv, "성적표.csv", "text/csv")
    else:
        st.info("아직 시험 기록이 없습니다.")

# ─────────────────────────────────────────
# 내 성적 (학생)
# ─────────────────────────────────────────
elif menu == "📊 내 성적":
    st.markdown("## 📊 내 성적")
    results = load_json(RESULTS_FILE, {})
    my_res  = results.get(st.session_state.username, [])

    if not my_res:
        st.info("아직 시험 기록이 없습니다. 본문 암기 시험을 응시해보세요!")
    else:
        avg = int(sum(r["score"] for r in my_res) / len(my_res))
        best = max(r["score"] for r in my_res)
        col1, col2, col3 = st.columns(3)
        with col1: st.markdown(f'<div class="stat-box"><div class="stat-number">{len(my_res)}</div><div class="stat-label">응시 횟수</div></div>', unsafe_allow_html=True)
        with col2: st.markdown(f'<div class="stat-box"><div class="stat-number">{avg}%</div><div class="stat-label">평균 점수</div></div>', unsafe_allow_html=True)
        with col3: st.markdown(f'<div class="stat-box"><div class="stat-number">{best}%</div><div class="stat-label">최고 점수</div></div>', unsafe_allow_html=True)

        st.markdown("---")
        st.markdown("#### 📋 시험 기록")
        df = pd.DataFrame(my_res)[["date","passage_title","score","correct","total"]]
        df.columns = ["날짜","지문","점수(%)","정답","전체"]
        st.dataframe(df[::-1], use_container_width=True, hide_index=True)

# ─────────────────────────────────────────
# 모의고사 지문 탭
# ─────────────────────────────────────────
elif menu == "📄 모의고사 지문":
    st.markdown("## 📄 모의고사 지문")
    st.markdown('<div class="sub-header">실제 모의고사 분석 지문 열람</div>', unsafe_allow_html=True)

    MOCK_FILE = f"{DATA_DIR}/mock_passages.json"
    mock_passages = load_json(MOCK_FILE, [])

    if st.session_state.role == "teacher":
        with st.expander("➕ 모의고사 지문 추가 (선생님 전용)", expanded=not mock_passages):
            st.markdown('<div class="card">', unsafe_allow_html=True)
            pdf_mock = st.file_uploader("PDF 업로드 (모의고사)", type=["pdf"], key="mock_pdf")
            extracted_mock = ""
            if pdf_mock and PDF_AVAILABLE:
                reader = PdfReader(pdf_mock)
                extracted_mock = " ".join(page.extract_text() or "" for page in reader.pages).strip()
                st.success(f"✅ 텍스트 추출 완료 ({len(extracted_mock)}자)")

            with st.form("mock_form"):
                m_year  = st.text_input("연도 (예: 2024)")
                m_month = st.selectbox("시행월", ["3월","4월","6월","7월","9월","10월","11월","수능"])
                m_num   = st.text_input("문제 번호 (예: 18-20)")
                m_title = st.text_input("제목/주제 (예: 주장 파악)")
                m_text  = st.text_area("지문 본문", value=extracted_mock, height=200)
                m_analysis = st.text_area("선생님 분석/해설 (선택)", height=100, placeholder="핵심 표현, 구문 분석, 출제 포인트 등")
                if st.form_submit_button("💾 저장"):
                    if m_year and m_text:
                        mock_passages.append({
                            "id": f"mock_{len(mock_passages)+1}",
                            "year": m_year,
                            "month": m_month,
                            "number": m_num,
                            "title": m_title,
                            "text": m_text,
                            "analysis": m_analysis,
                        })
                        save_json(MOCK_FILE, mock_passages)
                        st.success("✅ 저장 완료!"); st.rerun()
            st.markdown('</div>', unsafe_allow_html=True)

    if not mock_passages:
        st.info("등록된 모의고사 지문이 없습니다. 선생님이 지문을 추가하면 여기서 볼 수 있어요.")
    else:
        # 필터
        years = ["전체"] + sorted(list(set(p["year"] for p in mock_passages)), reverse=True)
        sel_year = st.selectbox("연도 필터", years)
        filtered = mock_passages if sel_year == "전체" else [p for p in mock_passages if p["year"] == sel_year]

        for p in filtered:
            with st.expander(f"📄 {p['year']} {p['month']} {p.get('number','')}번 — {p.get('title','')}"):
                st.markdown(f'<div class="exam-question">{p["text"]}</div>', unsafe_allow_html=True)
                if p.get("analysis"):
                    st.markdown("---")
                    st.markdown(f'<div class="card" style="border-left:3px solid #ff8c42;"><span class="badge badge-orange">선생님 해설</span><br><br>{p["analysis"]}</div>', unsafe_allow_html=True)

# ─────────────────────────────────────────
# 본문 변형문제 탭
# ─────────────────────────────────────────
elif menu == "📖 본문 변형문제":
    st.markdown("## 📖 본문 변형문제")
    st.markdown('<div class="sub-header">내신 교과서 본문 변형 문제</div>', unsafe_allow_html=True)

    VAR_FILE = f"{DATA_DIR}/variation_problems.json"
    var_problems = load_json(VAR_FILE, [])
    api_key = st.session_state.get("api_key", "")

    if st.session_state.role == "teacher":
        with st.expander("➕ 변형문제 추가 (선생님 전용)", expanded=not var_problems):
            st.markdown('<div class="card">', unsafe_allow_html=True)

            if not api_key:
                st.warning("⚠️ Claude API 키가 없으면 자동 생성이 안 돼요. 자료 업로드 탭에서 API 키를 먼저 입력하거나, 아래에서 직접 등록하세요.")

            tab_auto, tab_manual = st.tabs(["🤖 AI 자동 생성 (API 필요)", "✏️ 직접 등록"])

            with tab_auto:
                if not api_key:
                    st.info("🔑 API 키를 입력하면 활성화됩니다.")
                else:
                    with st.form("var_auto_form"):
                        src_passage = st.selectbox("원본 지문 선택", [p["title"] for p in get_passages()])
                        var_types = st.multiselect("변형 유형", ["순서배열", "문장삽입", "빈칸추론", "어법판단", "내용일치"], default=["빈칸추론"])
                        if st.form_submit_button("🤖 자동 생성"):
                            passages = get_passages()
                            src = next((p for p in passages if p["title"] == src_passage), None)
                            if src:
                                with st.spinner("Claude가 변형문제를 생성 중..."):
                                    try:
                                        import anthropic
                                        client = anthropic.Anthropic(api_key=api_key)
                                        prompt = f"""다음 영어 지문을 바탕으로 한국 고등학교 내신 시험 스타일의 변형문제를 만들어주세요.
유형: {', '.join(var_types)}
각 유형별로 문제와 정답을 포함해주세요.
JSON 배열로만 답하세요: [{{"type":"유형","question":"문제내용","answer":"정답","explanation":"해설"}}]

지문:
{src['full_text']}"""
                                        msg = client.messages.create(
                                            model="claude-haiku-4-5-20251001",
                                            max_tokens=1500,
                                            messages=[{"role":"user","content":prompt}]
                                        )
                                        raw = msg.content[0].text.strip()
                                        import re
                                        match = re.search(r'\[.*\]', raw, re.DOTALL)
                                        if match:
                                            problems = json.loads(match.group())
                                            for prob in problems:
                                                prob["source"] = src_passage
                                                prob["id"] = f"var_{len(var_problems)+1}"
                                                var_problems.append(prob)
                                            save_json(VAR_FILE, var_problems)
                                            st.success(f"✅ {len(problems)}개 변형문제 생성 완료!"); st.rerun()
                                    except Exception as e:
                                        st.error(f"API 오류: {e}")

            with tab_manual:
                with st.form("var_manual_form"):
                    v_source = st.text_input("출처 (예: 고2 내신 Unit3)")
                    v_type   = st.selectbox("유형", ["순서배열","문장삽입","빈칸추론","어법판단","내용일치","기타"])
                    v_q      = st.text_area("문제", height=150)
                    v_a      = st.text_area("정답 및 해설", height=80)
                    if st.form_submit_button("💾 저장"):
                        if v_q:
                            var_problems.append({
                                "id": f"var_{len(var_problems)+1}",
                                "source": v_source,
                                "type": v_type,
                                "question": v_q,
                                "answer": v_a,
                            })
                            save_json(VAR_FILE, var_problems)
                            st.success("✅ 저장 완료!"); st.rerun()
            st.markdown('</div>', unsafe_allow_html=True)

    if not var_problems:
        st.info("등록된 변형문제가 없습니다.")
    else:
        type_filter = ["전체"] + list(set(p.get("type","기타") for p in var_problems))
        sel_type = st.selectbox("유형 필터", type_filter)
        filtered_v = var_problems if sel_type == "전체" else [p for p in var_problems if p.get("type") == sel_type]

        for i, prob in enumerate(filtered_v):
            type_badge = f'<span class="badge badge-purple">{prob.get("type","")}</span>'
            with st.expander(f"{type_badge} {prob.get('source','')} — 문제 {i+1}", expanded=False):
                st.markdown(f'<div class="exam-question">{prob["question"]}</div>', unsafe_allow_html=True)
                if st.button("정답 보기 👁", key=f"vans_{i}"):
                    st.session_state[f"show_vans_{i}"] = not st.session_state.get(f"show_vans_{i}", False)
                if st.session_state.get(f"show_vans_{i}", False):
                    st.markdown(f'<div class="result-correct">✅ {prob.get("answer","")}</div>', unsafe_allow_html=True)

# ─────────────────────────────────────────
# 모의고사 변형문제 탭
# ─────────────────────────────────────────
elif menu == "🧪 모의고사 변형문제":
    st.markdown("## 🧪 모의고사 변형문제")
    st.markdown('<div class="sub-header">모의고사 지문 기반 변형 문제</div>', unsafe_allow_html=True)

    MOCK_VAR_FILE = f"{DATA_DIR}/mock_variation.json"
    mock_var = load_json(MOCK_VAR_FILE, [])
    api_key  = st.session_state.get("api_key", "")
    MOCK_FILE = f"{DATA_DIR}/mock_passages.json"
    mock_passages = load_json(MOCK_FILE, [])

    if st.session_state.role == "teacher":
        with st.expander("➕ 모의고사 변형문제 추가 (선생님 전용)", expanded=not mock_var):
            st.markdown('<div class="card">', unsafe_allow_html=True)
            tab_auto2, tab_manual2 = st.tabs(["🤖 AI 자동 생성 (API 필요)", "✏️ 직접 등록"])

            with tab_auto2:
                if not api_key:
                    st.info("🔑 자료 업로드 탭에서 API 키를 먼저 입력하세요.")
                elif not mock_passages:
                    st.info("먼저 모의고사 지문 탭에서 지문을 추가하세요.")
                else:
                    with st.form("mock_var_auto"):
                        sel_mock = st.selectbox("모의고사 지문 선택", [f"{p['year']} {p['month']} {p.get('number','')}번" for p in mock_passages])
                        mv_types = st.multiselect("변형 유형", ["빈칸추론","순서배열","문장삽입","어법판단","주제파악"], default=["빈칸추론","주제파악"])
                        if st.form_submit_button("🤖 자동 생성"):
                            idx = [f"{p['year']} {p['month']} {p.get('number','')}번" for p in mock_passages].index(sel_mock)
                            src_p = mock_passages[idx]
                            with st.spinner("Claude가 생성 중..."):
                                try:
                                    import anthropic
                                    client = anthropic.Anthropic(api_key=api_key)
                                    prompt = f"""다음 수능/모의고사 영어 지문으로 변형문제를 만들어주세요.
유형: {', '.join(mv_types)}
JSON 배열로만 답하세요: [{{"type":"유형","question":"문제내용","answer":"정답","explanation":"해설"}}]

지문:
{src_p['text']}"""
                                    msg = client.messages.create(
                                        model="claude-haiku-4-5-20251001",
                                        max_tokens=1500,
                                        messages=[{"role":"user","content":prompt}]
                                    )
                                    raw = msg.content[0].text.strip()
                                    import re
                                    match = re.search(r'\[.*\]', raw, re.DOTALL)
                                    if match:
                                        problems = json.loads(match.group())
                                        for prob in problems:
                                            prob["source"] = sel_mock
                                            prob["id"] = f"mv_{len(mock_var)+1}"
                                            mock_var.append(prob)
                                        save_json(MOCK_VAR_FILE, mock_var)
                                        st.success(f"✅ {len(problems)}개 생성 완료!"); st.rerun()
                                except Exception as e:
                                    st.error(f"오류: {e}")

            with tab_manual2:
                with st.form("mock_var_manual"):
                    mv_src  = st.text_input("출처 (예: 2024 6월 모의 18번)")
                    mv_type = st.selectbox("유형", ["빈칸추론","순서배열","문장삽입","어법판단","주제파악","기타"])
                    mv_q    = st.text_area("문제", height=150)
                    mv_a    = st.text_area("정답 및 해설", height=80)
                    if st.form_submit_button("💾 저장"):
                        if mv_q:
                            mock_var.append({"id":f"mv_{len(mock_var)+1}","source":mv_src,"type":mv_type,"question":mv_q,"answer":mv_a})
                            save_json(MOCK_VAR_FILE, mock_var)
                            st.success("✅ 저장 완료!"); st.rerun()
            st.markdown('</div>', unsafe_allow_html=True)

    if not mock_var:
        st.info("등록된 모의고사 변형문제가 없습니다.")
    else:
        mtype_filter = ["전체"] + list(set(p.get("type","기타") for p in mock_var))
        sel_mtype = st.selectbox("유형 필터", mtype_filter)
        filtered_mv = mock_var if sel_mtype == "전체" else [p for p in mock_var if p.get("type") == sel_mtype]

        for i, prob in enumerate(filtered_mv):
            type_badge = f'<span class="badge badge-orange">{prob.get("type","")}</span>'
            with st.expander(f"{type_badge} {prob.get('source','')} — 문제 {i+1}"):
                st.markdown(f'<div class="exam-question">{prob["question"]}</div>', unsafe_allow_html=True)
                if st.button("정답 보기 👁", key=f"mvans_{i}"):
                    st.session_state[f"show_mvans_{i}"] = not st.session_state.get(f"show_mvans_{i}", False)
                if st.session_state.get(f"show_mvans_{i}", False):
                    st.markdown(f'<div class="result-correct">✅ {prob.get("answer","")}</div>', unsafe_allow_html=True)
