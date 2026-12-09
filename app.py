import streamlit as st
import pandas as pd
from datetime import datetime
from io import BytesIO
import gspread
from google.oauth2.service_account import Credentials

# ------------------------------------------------------------------------------
# [설정] 실제 배포된 Streamlit 앱 주소 반영 완료
# ------------------------------------------------------------------------------
APP_URL = "https://christian-mbti-zaxxci7c7cfmnafkdqveie.streamlit.app"

# 1. 페이지 기본 설정 (모바일 최적화)
st.set_page_config(
    page_title="하나님이 지으신 나의 모습 - 간이 MBTI",
    page_icon="✝️",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# 2. 모바일 친화적 모던 UI CSS
st.markdown("""
<style>
    @import url('https://cdn.jsdelivr.net/gh/orioncactus/pretendard/dist/web/static/pretendard.css');

    .stApp {
        background: linear-gradient(135deg, #fdfbfb 0%, #ebedee 45%, #e0e7ff 100%);
        font-family: 'Pretendard', -apple-system, BlinkMacSystemFont, sans-serif;
        color: #0f172a;
    }

    header[data-testid="stHeader"] {
        background: transparent !important;
    }
    .block-container {
        padding-top: 1.5rem !important;
        padding-bottom: 3rem !important;
        max-width: 640px !important;
    }

    .title-container {
        text-align: center;
        padding: 8px 0 20px 0;
    }
    .badge-pill {
        display: inline-block;
        background: #eef2ff;
        color: #4338ca;
        font-size: 0.82rem;
        font-weight: 700;
        padding: 5px 14px;
        border-radius: 999px;
        margin-bottom: 10px;
        border: 1px solid #c7d2fe;
    }
    .main-title {
        color: #0f172a;
        font-size: 2.02rem;
        font-weight: 800;
        margin-bottom: 6px;
        letter-spacing: -0.7px;
        word-break: keep-all;
    }
    .sub-title {
        color: #475569;
        font-size: 0.96rem;
        font-weight: 500;
        word-break: keep-all;
    }

    .guide-box {
        background-color: #f8fafc;
        border-left: 4px solid #4f46e5;
        padding: 13px 15px;
        border-radius: 10px;
        font-size: 0.92rem;
        color: #334155;
        font-weight: 600;
        margin-bottom: 18px;
        line-height: 1.52;
        word-break: keep-all;
    }

    div[data-testid="stVerticalBlockBorderWrapper"] {
        background-color: #ffffff !important;
        border: 1px solid rgba(255, 255, 255, 0.9) !important;
        border-radius: 22px !important;
        padding: 24px 20px !important;
        box-shadow: 0 12px 24px -6px rgba(15, 23, 42, 0.07) !important;
        margin-bottom: 18px !important;
    }

    .stTabs [data-baseweb="tab-list"] {
        background-color: rgba(255, 255, 255, 0.78);
        padding: 5px;
        border-radius: 14px;
        gap: 4px;
        margin-bottom: 18px;
    }
    .stTabs [data-baseweb="tab"] {
        flex: 1;
        height: 44px;
        border-radius: 10px !important;
        font-size: 0.9rem !important;
        font-weight: 700 !important;
        color: #64748b !important;
        border: none !important;
    }
    .stTabs [aria-selected="true"] {
        background-color: #ffffff !important;
        color: #4f46e5 !important;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06) !important;
    }
    .stTabs [data-baseweb="tab-highlight"] {
        display: none !important;
    }

    label[data-testid="stWidgetLabel"] p {
        color: #1e293b !important;
        font-weight: 700 !important;
        font-size: 0.95rem !important;
    }
    div[data-baseweb="input"] > div {
        border-radius: 12px !important;
        border-color: #cbd5e1 !important;
        background-color: #f8fafc !important;
        min-height: 46px !important;
    }

    .question-badge {
        display: inline-block;
        background-color: #eef2ff;
        color: #4f46e5;
        font-weight: 800;
        font-size: 0.88rem;
        padding: 4px 12px;
        border-radius: 8px;
        margin-bottom: 10px;
    }
    .question-title {
        font-size: 1.32rem;
        font-weight: 800;
        color: #0f172a;
        margin-bottom: 20px;
        line-height: 1.45;
        word-break: keep-all;
    }

    div[role="radiogroup"] {
        gap: 12px;
    }
    div[role="radiogroup"] > label {
        background-color: #f8fafc !important;
        border: 2px solid #e2e8f0 !important;
        padding: 18px 16px !important;
        border-radius: 16px !important;
        transition: all 0.18s ease !important;
        cursor: pointer;
        margin: 0 !important;
    }
    div[role="radiogroup"] > label:hover {
        border-color: #818cf8 !important;
        background-color: #eef2ff !important;
    }
    div[role="radiogroup"] > label:has(input:checked) {
        border-color: #4f46e5 !important;
        background-color: #eef2ff !important;
        box-shadow: 0 4px 12px rgba(79, 70, 229, 0.14) !important;
    }
    div[role="radiogroup"] label p {
        font-size: 1.06rem !important;
        font-weight: 600 !important;
        color: #1e293b !important;
        line-height: 1.48 !important;
        word-break: keep-all;
    }

    .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #4f46e5 0%, #3b82f6 100%) !important;
        color: #ffffff !important;
        border-radius: 14px !important;
        font-weight: 700 !important;
        font-size: 1.05rem !important;
        min-height: 50px !important;
        border: none !important;
        box-shadow: 0 6px 14px -3px rgba(79, 70, 229, 0.35) !important;
    }
    .stButton > button[kind="secondary"] {
        background-color: #f1f5f9 !important;
        color: #334155 !important;
        border-radius: 14px !important;
        font-weight: 700 !important;
        font-size: 1.02rem !important;
        min-height: 50px !important;
        border: 1px solid #cbd5e1 !important;
    }

    .stProgress > div > div > div > div {
        background: linear-gradient(90deg, #4f46e5, #3b82f6) !important;
    }

    .report-hero {
        background: linear-gradient(135deg, #eef2ff 0%, #e0e7ff 100%);
        border-radius: 18px;
        padding: 24px 16px;
        text-align: center;
        margin-bottom: 18px;
    }
    .report-mbti {
        color: #4f46e5;
        font-size: 3.6rem;
        font-weight: 900;
        letter-spacing: 3px;
        margin: 4px 0;
        line-height: 1.1;
    }
    .report-alias {
        color: #1e293b;
        font-size: 1.25rem;
        font-weight: 800;
        margin-bottom: 10px;
        word-break: keep-all;
    }
    .tag-chip {
        display: inline-block;
        background-color: #ffffff;
        color: #4f46e5;
        font-size: 0.82rem;
        font-weight: 700;
        padding: 4px 11px;
        border-radius: 999px;
        margin: 3px;
    }
    .info-section {
        background-color: #f8fafc;
        border-left: 4px solid #4f46e5;
        border-radius: 12px;
        padding: 14px 16px;
        margin-bottom: 12px;
    }
    .info-section-title {
        font-size: 1rem;
        font-weight: 800;
        color: #0f172a;
        margin-bottom: 5px;
    }
    .info-section-text {
        font-size: 0.94rem;
        color: #334155;
        line-height: 1.58;
        margin: 0;
        word-break: keep-all;
    }
    .verse-box {
        background-color: #fefce8;
        border-left: 4px solid #eab308;
        border-radius: 12px;
        padding: 14px 16px;
        margin-top: 14px;
        font-size: 0.92rem;
        color: #713f12;
        line-height: 1.58;
        word-break: keep-all;
    }
</style>
""", unsafe_allow_html=True)

# 3. 정제된 20개 문항 데이터 (심사위원 피드백 반영: 19번 문항 보편화)
QUESTIONS = [
    # E / I (1~5번)
    {"q": "주일 예배가 끝나면 나는", "a": "로비나 식당에서 성도님들과 인사 나누고 교제하는 시간이 즐겁다.", "b": "조용히 말씀을 되새기며 집으로 가는 게 편하다.", "type_a": "E", "type_b": "I"},
    {"q": "새가족이 왔을 때 나는", "a": "먼저 다가가 인사하고 이것저것 안내해 드린다.", "b": "따뜻하게 눈인사하고, 다음에 만나면 천천히 친해진다.", "type_a": "E", "type_b": "I"},
    {"q": "나에게 더 깊은 은혜가 되는 기도는", "a": "여럿이 함께 소리 내어 부르짖는 통성기도다.", "b": "혼자 골방에서 드리는 조용한 기도다.", "type_a": "E", "type_b": "I"},
    {"q": "소그룹(구역·셀·목장) 모임에서 나는", "a": "내 이야기를 먼저 꺼내며 나눔의 물꼬를 튼다.", "b": "다른 분들 이야기를 충분히 듣고 나서 입을 연다.", "type_a": "E", "type_b": "I"},
    {"q": "수련회나 행사를 마치고 집에 오면", "a": "사람들과 함께해서 오히려 힘이 난다.", "b": "은혜는 받았지만 혼자 쉬면서 회복할 시간이 필요하다.", "type_a": "E", "type_b": "I"},
    # S / N (6~10번)
    {"q": "성경을 읽을 때 나는", "a": "본문의 인물, 장소, 사건을 구체적으로 따라가는 게 좋다.", "b": "이 말씀이 성경 전체에서 어떤 의미인지, 큰 흐름이 궁금하다.", "type_a": "S", "type_b": "N"},
    {"q": "큐티할 때 주로 붙잡는 것은", "a": "오늘 당장 실천할 한 가지 적용이다.", "b": "마음에 떠오르는 깨달음과 묵상의 깊이다.", "type_a": "S", "type_b": "N"},
    {"q": "은혜가 되는 설교는", "a": "생활 속 예화가 풍부하고 실제적인 설교다.", "b": "말씀의 깊은 뜻과 영적 통찰을 열어 주는 설교다.", "type_a": "S", "type_b": "N"},
    {"q": "교회의 새 사역을 의논할 때 나는", "a": "\"작년에 해 보니 이랬다\"며 경험과 사실을 먼저 말한다.", "b": "\"이렇게 하면 교회가 새로워질 것 같다\"며 그림을 그린다.", "type_a": "S", "type_b": "N"},
    {"q": "천국이나 하나님 나라를 생각하면", "a": "오늘 내 삶의 자리에서 이뤄야 할 일들이 먼저 떠오른다.", "b": "장차 완성될 하나님 나라의 모습을 그려 보게 된다.", "type_a": "S", "type_b": "N"},
    # T / F (11~15번)
    {"q": "교우가 힘든 일을 털어놓으면 나는", "a": "어떻게 하면 좋을지 말씀에 비추어 방향을 함께 찾는다.", "b": "손을 잡고 함께 울며 그 마음을 먼저 품는다.", "type_a": "T", "type_b": "F"},
    {"q": "나는 하나님을 주로", "a": "공의롭고 신실하신 분으로 경험한다.", "b": "따뜻하게 품어 주시는 사랑의 아버지로 경험한다.", "type_a": "T", "type_b": "F"},
    {"q": "봉사팀 안에서 갈등이 생기면", "a": "무엇이 옳은지 원칙과 절차대로 정리하는 게 먼저다.", "b": "서로 마음 상하지 않게 관계를 회복하는 게 먼저다.", "type_a": "T", "type_b": "F"},
    {"q": "내 신앙이 자라는 데 더 큰 힘이 된 것은", "a": "교리와 말씀을 이해하고 \"그렇구나\" 납득했을 때다.", "b": "찬양이나 기도 중에 하나님의 사랑을 깊이 느꼈을 때다.", "type_a": "T", "type_b": "F"},
    {"q": "교회 일을 결정할 때 나는", "a": "무엇이 합리적이고 바른지를 먼저 따진다.", "b": "이 결정으로 상처받는 분은 없을지를 먼저 살핀다.", "type_a": "T", "type_b": "F"},
    # J / P (16~20번)
    {"q": "나의 성경 읽기는", "a": "1년 1독 계획표를 세워 날마다 정해진 분량을 읽는다.", "b": "그날 마음이 가는 본문을 펼쳐 깊이 읽는다.", "type_a": "J", "type_b": "P"},
    {"q": "기도 시간은", "a": "새벽기도처럼 정해진 시간에 꾸준히 드린다.", "b": "운전하거나 걸을 때 등 일상 속에서 수시로 드린다.", "type_a": "J", "type_b": "P"},
    {"q": "행사 준비를 맡으면", "a": "미리 일정표를 짜고 역할을 분담해 둔다.", "b": "큰 틀만 정하고 상황 따라 유연하게 진행한다.", "type_a": "J", "type_b": "P"},
    {"q": "주보에 없던 순서나 일정이 갑자기 생기면", "a": "조금 당황스럽고 미리 알았으면 좋겠다.", "b": "자연스럽게 흐름을 따라가며 유연하게 받아들인다.", "type_a": "J", "type_b": "P"},
    {"q": "나의 헌신 스타일은", "a": "맡은 자리를 정해진 방식으로 성실하게 오래 지킨다.", "b": "필요가 보이는 곳에 그때그때 기쁘게 달려간다.", "type_a": "J", "type_b": "P"},
]

# 4. 16가지 유형별 "이런 지체입니다"
MBTI_DESC = {
    "ISTJ": {
        "alias": "한결같이 자리를 지키는 신실한 지체",
        "tags": ["#성실한청지기", "#말씀실천가", "#공동체의기둥"],
        "summary": "정해진 예배와 기도 시간을 묵묵히 지키며, 한번 맡은 섬김을 끝까지 정확하게 감당하는 든든한 청지기입니다. 화려하지 않아도 공동체가 흔들리지 않도록 지탱하는 기둥 같은 존재입니다.",
        "ministry": "예배 안내·위원, 재정·행정 관리, 성경 통독반 운영, 교회 비품 및 시설 관리",
        "verse": "“맡은 자들에게 구할 것은 충성이니라” (고린도전서 4:2)",
        "match": "ESFP, ESTP (진지한 신앙 일상에 밝은 웃음과 생기를 불어넣어 주는 지체)"
    },
    "ISFJ": {
        "alias": "조용히 품고 돌보는 따뜻한 지체",
        "tags": ["#세심한중보기도", "#조용한헌신", "#온유한섬김"],
        "summary": "성도들의 표정과 작은 필요까지 세심하게 살피고 기억하는 따뜻한 마음의 소유자입니다. 이름 없이 빛도 없이 섬기는 자리에서 주님과 깊은 교제를 누립니다.",
        "ministry": "새가족 돌봄·심방, 애찬·식당 봉사, 중보기도팀, 영아·유치부 교사",
        "verse": "“너희가 여기 내 형제 중에 지극히 작은 자 하나에게 한 것이 곧 내게 한 것이니라” (마태복음 25:40)",
        "match": "ESFP, ESTP (나의 조용한 헌신에 밝은 에너지로 보답해 주는 지체)"
    },
    "INFJ": {
        "alias": "깊은 묵상으로 공동체를 비추는 지체",
        "tags": ["#영적통찰력", "#깊은골방기도", "#진정한위로자"],
        "summary": "말씀의 깊은 영적 의미를 묵상하고, 지체들의 내면의 아픔에 진심으로 공감하는 통찰력 있는 지체입니다. 조용하지만 깊이 있는 나눔으로 공동체에 영적 방향을 제시합니다.",
        "ministry": "중보기도 사역, 소그룹 리더·양육 교사, 문서·묵상집 편집, 상담 및 돌봄",
        "verse": "“오직 여호와를 앙망하는 자는 새 힘을 얻으리니” (이사야 40:31)",
        "match": "ENFP, ENTP (내 깊은 묵상을 흥미롭게 들어주고 넓혀 주는 지체)"
    },
    "INTJ": {
        "alias": "하나님 나라의 큰 그림을 설계하는 지체",
        "tags": ["#성경원리탐구", "#사역전략가", "#단단한신념"],
        "summary": "성경의 전체 흐름과 교리를 깊이 이해할 때 확신이 자라며, 공동체가 더 건강하게 세워지도록 장기적인 비전과 시스템을 설계하는 전략가입니다.",
        "ministry": "양육·제자훈련 커리큘럼 기획, 수련회·행사 총괄 기획, 미디어·온라인 사역 설계",
        "verse": "“너희는 이 세대를 본받지 말고 오직 마음을 새롭게 함으로 변화를 받아 하나님의 선하시고 기뻐하시고 온전하신 뜻이 무엇인지 분별하도록 하라” (로마서 12:2)",
        "match": "ENFP, ENTP (나의 전략에 신선한 영감과 따뜻함을 더해 주는 지체)"
    },
    "ISTP": {
        "alias": "묵묵히 손길로 사랑을 전하는 지체",
        "tags": ["#실전해결사", "#담백한헌신", "#침착한조력자"],
        "summary": "긴 말보다 실제적인 손길과 행동으로 이웃을 섬기는 실용적인 일꾼입니다. 교회 행사나 현장에서 돌발 상황이 생겨도 당황하지 않고 가장 현실적인 해결책을 찾아냅니다.",
        "ministry": "방송·음향·영상 엔지니어, 차량 운행, 시설 수리 및 현장 세팅, 구제·봉사 현장 실무",
        "verse": "“우리가 말과 혀로만 사랑하지 말고 행함과 진실함으로 하자” (요한일서 3:18)",
        "match": "ESFJ, ESTJ (나의 자유로움을 존중하며 세심하게 챙겨 주는 지체)"
    },
    "ISFP": {
        "alias": "온유한 마음으로 예배하는 감성 지체",
        "tags": ["#찬양과예배", "#평화로운분위기", "#있는그대로수용"],
        "summary": "주님과 동행하는 일상의 소소한 은혜를 소중히 여기며, 누구든 편견 없이 따뜻하게 받아주는 온유한 예배자입니다. 공동체 안에 평화롭고 부드러운 온기를 흘려보냅니다.",
        "ministry": "찬양팀·악기 연주, 교회 공간·꽃꽂이·디자인, 어린이부 섬김, 일대일 따뜻한 교제",
        "verse": "“온유한 자는 복이 있나니 그들이 땅을 기업으로 받을 것임이요” (마태복음 5:5)",
        "match": "ENFJ, ESFJ (나의 감성을 이해하고 따뜻하게 이끌어 주는 지체)"
    },
    "INFP": {
        "alias": "진실한 마음으로 은혜를 나누는 지체",
        "tags": ["#순수한열정", "#깊은공감", "#진심어린기도"],
        "summary": "하나님 앞에서의 진실한 마음을 가장 귀하게 여기며, 힘든 지체의 눈물에 함께 울어주는 따뜻한 영혼입니다. 은혜받은 말씀을 삶과 글, 기도로 진정성 있게 풀어냅니다.",
        "ministry": "중보기도팀, 주보·간증·문화 콘텐츠 제작, 소외 이웃 섬김, 청소년·청년 멘토링",
        "verse": "“무릇 지킬 만한 것보다 더욱 네 마음을 지키라 생명의 근원이 이에서 남이니라” (잠언 4:23)",
        "match": "ENFJ, ENTJ (나의 순수한 비전을 응원하고 현실로 이끌어 주는 지체)"
    },
    "INTP": {
        "alias": "진리의 깊이를 탐구하는 사색가 지체",
        "tags": ["#말씀원리탐구", "#깊은질문", "#지적호기심"],
        "summary": "성경 본문의 원리와 신앙의 본질을 스스로 깊이 납득할 때까지 탐구하는 사색가입니다. 표면적인 답에 머물지 않고 본질을 꿰뚫는 질문으로 공동체의 생각을 넓혀 줍니다.",
        "ministry": "성경 공부·독서 나눔 인도, 변증·신앙 Q&A 정리, 온라인 콘텐츠 및 자료 아카이빙",
        "verse": "“진리를 알지니 진리가 너희를 자유롭게 하리라” (요한복음 8:32)",
        "match": "ENTJ, ESTJ (나의 아이디어를 체계적인 사역으로 실현해 주는 지체)"
    },
    "ESTP": {
        "alias": "기쁨으로 달려가는 행동파 지체",
        "tags": ["#즉각순종", "#분위기메이커", "#활기찬섬김"],
        "summary": "필요가 보이는 곳이면 고민하기보다 먼저 발로 뛰며 사랑을 실천하는 행동파입니다. 유쾌하고 시원시원한 에너지로 어색한 자리도 금세 화기애애하게 만듭니다.",
        "ministry": "야외 수련회·체육대회 진행, 지역 봉사·전도 활동, 주차 및 현장 안내, 청년부 친교 리더",
        "verse": "“네 힘을 다하여 일을 할지어다” (전도서 9:10)",
        "match": "ISFJ, ISTJ (나의 추진력에 안정감과 세심함을 더해 주는 지체)"
    },
    "ESFP": {
        "alias": "공동체에 웃음을 선물하는 기쁨의 지체",
        "tags": ["#인간비타민", "#따뜻한환영", "#즐거운찬양"],
        "summary": "성도들과 함께 찬양하고 교제하며 웃는 자리에서 큰 은혜를 누리는 분위기 메이커입니다. 처음 온 새가족도 금세 마음을 열게 만드는 따뜻한 친화력을 가졌습니다.",
        "ministry": "새가족 환영팀, 레크리에이션·찬양 인도, 주일학교 교사, 친교·다과 섬김",
        "verse": "“주 안에서 항상 기뻐하라 내가 다시 말하노니 기뻐하라” (빌립보서 4:4)",
        "match": "ISTJ, ISFJ (나의 자유분방함을 든든하게 받쳐 주는 지체)"
    },
    "ENFP": {
        "alias": "새 일을 꿈꾸며 축복을 흘려보내는 지체",
        "tags": ["#은혜의메신저", "#창의적비전", "#격려왕"],
        "summary": "하나님이 행하실 새로운 일을 기대하며 가슴이 뛰는 열정파입니다. 지체 한 사람 한 사람의 장점을 발견해 진심으로 축복하고 세워 주는 따뜻한 격려자입니다.",
        "ministry": "새가족 정착 도우미, 선교·아웃리치 기획, 소그룹 활성화 리더, 청년·청소년 사역",
        "verse": "“보라 내가 새 일을 행하리니 이제 나타낼 것이라” (이사야 43:19)",
        "match": "INFJ, INTJ (나의 반짝이는 아이디어를 깊이 있게 정리해 주는 지체)"
    },
    "ENTP": {
        "alias": "새로운 길과 아이디어를 여는 혁신가 지체",
        "tags": ["#창의적사역", "#활발한나눔", "#틀을깨는시선"],
        "summary": "기존의 익숙한 방식에 머물지 않고 다음 세대와 이웃에게 복음을 더 잘 전할 새로운 방법을 고민하는 혁신가입니다. 활기찬 대화와 통찰로 모임에 신선한 바람을 불어넣습니다.",
        "ministry": "신규 사역·문화 행사 기획, 청년부 토론·북클럽 리더, 미디어·홍보 아이디어 팀",
        "verse": "“새 포도주는 새 부대에 넣어야 할 것이니라” (누가복음 5:38)",
        "match": "INFJ, INTJ (나의 거침없는 아이디어를 차분히 받아 주는 지체)"
    },
    "ESTJ": {
        "alias": "질서와 추진력으로 사역을 세우는 지체",
        "tags": ["#든든한리더십", "#체계적준비", "#책임감끝판왕"],
        "summary": "맡겨진 사역의 일정과 역할을 명확하게 정리해 끝까지 완수하는 든든한 리더입니다. 수련회나 큰 행사가 흔들림 없이 진행되도록 중심을 잡아주는 실행력을 지녔습니다.",
        "ministry": "행사·수련회 준비위원장, 부서 총무·운영팀, 제직회·위원회 실무 리더",
        "verse": "“모든 것을 품위 있게 하고 질서 있게 하라” (고린도전서 14:40)",
        "match": "ISFP, ISTP (나의 추진력에 유연함과 여유를 선물해 주는 지체)"
    },
    "ESFJ": {
        "alias": "사랑으로 성도를 하나로 묶는 환대 지체",
        "tags": ["#화합의중심", "#세심한챙김", "#따뜻한목자"],
        "summary": "소외되는 지체 없이 모두가 한 가족처럼 어울릴 수 있도록 살뜰히 챙기는 따뜻한 소통가입니다. 안부 인사와 식사 교제로 공동체의 사랑을 눈에 보이게 실천합니다.",
        "ministry": "구역·셀·목장 리더, 새가족 정착반, 애찬·친교 부서, 경조사·심방 연결",
        "verse": "“서로 돌아보아 사랑과 선행을 격려하며” (히브리서 10:24)",
        "match": "ISFP, ISTP (나의 세심한 배려를 부담 없이 편하게 받아 주는 지체)"
    },
    "ENFJ": {
        "alias": "지체들을 세우고 격려하는 영적 리더",
        "tags": ["#동기부여장인", "#진심어린권면", "#함께자라는공동체"],
        "summary": "지체들의 믿음이 자라도록 진심으로 응원하고 이끌어 주는 따뜻한 리더입니다. 은혜받은 말씀을 열정적으로 나누며 공동체가 한마음으로 나아가도록 다리를 놓습니다.",
        "ministry": "소그룹·양육 리더, 수련회 조장, 새가족 양육 교사, 공동체 화합·중재 역할",
        "verse": "“우리가 선을 행하되 낙심하지 말지니 포기하지 아니하면 때가 이르매 거두리라” (갈라디아서 6:9)",
        "match": "INFP, ISFP (나의 진심을 깊이 이해하고 따뜻하게 지지해 주는 지체)"
    },
    "ENTJ": {
        "alias": "비전을 향해 담대히 나아가는 지휘관 지체",
        "tags": ["#비전실현가", "#명쾌한결단", "#압도적추진력"],
        "summary": "하나님이 주신 비전을 향해 공동체의 은사를 이끌어 목표를 성취하는 담대한 리더입니다. 어려운 과제 앞에서도 믿음으로 길을 열어가는 강한 추진력을 가졌습니다.",
        "ministry": "선교·개척 프로젝트 총괄, 부서장·회장단, 비전 수립 및 사역 구조 개편",
        "verse": "“강하고 담대하라 두려워하지 말며 놀라지 말라 네가 어디로 가든지 네 하나님 여호와가 너와 함께 하느니라” (여호수아 1:9)",
        "match": "INFP, INTP (나의 추진력에 깊은 통찰과 창의성을 더해 주는 지체)"
    }
}

# 5. 데이터 저장·조회·엑셀 생성 모듈
COLUMNS = ["검사일시", "참여자 이름", "비밀번호", "E/I", "S/N", "T/F", "J/P", "최종 MBTI"]

def get_gspread_worksheet():
    try:
        if "connections" not in st.secrets or "gsheets" not in st.secrets["connections"]:
            return None
        gs_cfg = dict(st.secrets["connections"]["gsheets"])
        spreadsheet_url = gs_cfg.get("spreadsheet", "")
        if not spreadsheet_url:
            return None
        scopes = [
            "https://www.googleapis.com/auth/spreadsheets",
            "https://www.googleapis.com/auth/drive"
        ]
        creds = Credentials.from_service_account_info(gs_cfg, scopes=scopes)
        gc = gspread.authorize(creds)
        sh = gc.open_by_url(spreadsheet_url)
        ws = sh.sheet1
        if not ws.row_values(1):
            ws.append_row(COLUMNS, value_input_option="USER_ENTERED")
        return ws
    except Exception:
        return None

@st.cache_resource
def get_shared_store():
    return []

def load_all_results() -> pd.DataFrame:
    ws = get_gspread_worksheet()
    if ws is not None:
        try:
            records = ws.get_all_records()
            if not records:
                return pd.DataFrame(columns=COLUMNS)
            df = pd.DataFrame(records)
            if "비밀번호" in df.columns:
                df["비밀번호"] = df["비밀번호"].astype(str).str.replace(r"\.0$", "", regex=True).str.zfill(4)
            return df
        except Exception:
            pass

    store = get_shared_store()
    if not store:
        return pd.DataFrame(columns=COLUMNS)
    return pd.DataFrame(store, columns=COLUMNS)

def save_result(name: str, password: str, scores: dict, mbti_type: str):
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    pw_str = str(password).zfill(4)

    ws = get_gspread_worksheet()
    if ws is not None:
        try:
            row_values = [
                now,
                name,
                f"'{pw_str}",
                scores["EI"],
                scores["SN"],
                scores["TF"],
                scores["JP"],
                mbti_type
            ]
            ws.append_row(row_values, value_input_option="USER_ENTERED")
            return "gsheet"
        except Exception:
            pass

    store = get_shared_store()
    store.append({
        "검사일시": now,
        "참여자 이름": name,
        "비밀번호": pw_str,
        "E/I": scores["EI"],
        "S/N": scores["SN"],
        "T/F": scores["TF"],
        "J/P": scores["JP"],
        "최종 MBTI": mbti_type
    })
    return "excel_memory"

def convert_df_to_excel(df: pd.DataFrame) -> bytes:
    output = BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="하나님이_지으신_나의_모습")
    return output.getvalue()

# 6. 결과 리포트 렌더링 함수
def render_mbti_report(user_name: str, mbti_type: str, score_dict: dict = None, exam_date: str = None):
    desc = MBTI_DESC.get(mbti_type, MBTI_DESC["ISTJ"])
    tags_html = "".join([f"<span class='tag-chip'>{t}</span>" for t in desc["tags"]])

    st.markdown(
        f"<div class='report-hero'>"
        f"<span class='badge-pill'>✝️ {user_name} 님은 이런 지체입니다</span>"
        f"<div class='report-mbti'>{mbti_type}</div>"
        f"<div class='report-alias'>“{desc['alias']}”</div>"
        f"<div>{tags_html}</div>"
        f"</div>",
        unsafe_allow_html=True
    )

    if score_dict:
        c1, c2 = st.columns(2)
        c1.metric("에너지 방향 (E/I)", score_dict.get("EI", ""))
        c2.metric("인식 방식 (S/N)", score_dict.get("SN", ""))
        c3, c4 = st.columns(2)
        c3.metric("판단 기준 (T/F)", score_dict.get("TF", ""))
        c4.metric("생활 양식 (J/P)", score_dict.get("JP", ""))
        st.caption("※ 3 : 2 비율로 나온 영역은 양쪽 성향을 상황에 맞게 고르게 활용하는 유연한 모습입니다.")
        st.markdown("<div style='height: 6px;'></div>", unsafe_allow_html=True)

    st.markdown(
        f"<div class='info-section'>"
        f"<div class='info-section-title'>🙏 하나님이 지으신 나의 모습 & 강점</div>"
        f"<p class='info-section-text'>{desc['summary']}</p>"
        f"</div>"
        f"<div class='info-section' style='border-left-color: #10b981;'>"
        f"<div class='info-section-title'>🤝 잘 맞는 섬김 영역</div>"
        f"<p class='info-section-text'>{desc['ministry']}</p>"
        f"</div>"
        f"<div class='info-section' style='border-left-color: #f59e0b;'>"
        f"<div class='info-section-title'>📖 기억할 말씀 한 구절</div>"
        f"<p class='info-section-text'><b>{desc['verse']}</b></p>"
        f"</div>"
        f"<div class='info-section' style='border-left-color: #ec4899;'>"
        f"<div class='info-section-title'>💞 서로를 채워 주는 동역자 유형</div>"
        f"<p class='info-section-text'>{desc['match']}</p>"
        f"</div>",
        unsafe_allow_html=True
    )

    with st.expander("📋 소그룹·단톡방 나눔용 요약 복사하기"):
        share_summary = (
            f"[하나님이 지으신 나의 모습 테스트 결과]\n"
            f"• 이름: {user_name}\n"
            f"• 유형: {mbti_type} ({desc['alias']})\n"
            f"• 잘 맞는 섬김: {desc['ministry']}\n"
            f"• 기억할 말씀: {desc['verse']}\n"
            f"👉 참여 링크: {APP_URL}"
        )
        st.code(share_summary, language=None)

    st.markdown(
        f"<div class='verse-box'>"
        f"🌿 <b>함께 나누는 말씀 (고린도전서 12:12):</b> 몸은 하나인데 많은 지체가 있고 몸의 지체가 많으나 한 몸임과 같이 그리스도도 그러하니라.<br>"
        f"<span style='font-size: 0.85rem; color: #854d0e;'>※ 성격은 영성의 깊이가 아니며, 본 활동은 공식 MBTI가 아닌 공동체 교제를 위한 간이 성격유형 활동입니다.</span>"
        f"</div>",
        unsafe_allow_html=True
    )
    if exam_date:
        st.caption(f"📅 참여 일시: {exam_date}")

# 7. 세션 상태 초기화
if "step" not in st.session_state:
    st.session_state.step = 1
    st.session_state.current_q = 0
    st.session_state.user_info = {}
    st.session_state.answers = {}
    st.session_state.result_mbti = None
    st.session_state.result_scores = None
    st.session_state.is_saved = False
if "admin_auth" not in st.session_state:
    st.session_state.admin_auth = False

# 상단 타이틀
st.markdown("""
<div class='title-container'>
    <div class='badge-pill'>✝️ 공동체 교제를 위한 간이 성격유형 테스트</div>
    <div class='main-title'>✨ 하나님이 지으신 나의 모습</div>
    <div class='sub-title'>서로 다른 은사와 성향으로 한 몸을 이루는 우리</div>
</div>
""", unsafe_allow_html=True)

tab1, tab2, tab3 = st.tabs(["📝 테스트 하기", "🔍 내 결과 확인", "📊 대시보드"])

# ==============================================================================
# TAB 1: 테스트 하기
# ==============================================================================
with tab1:
    if st.session_state.step == 1:
        with st.container(border=True):
            st.markdown(
                "<div class='guide-box'>"
                "💡 <b>안내:</b> \"이렇게 해야 한다\"보다 <b>\"나는 실제로 이렇다\"</b>에 가까운 답을 고르세요. 어느 쪽을 골라도 하나님이 주신 고유한 모습입니다."
                "</div>",
                unsafe_allow_html=True
            )

            name = st.text_input("참여자 이름", placeholder="이름 또는 직분/닉네임을 입력하세요")
            password = st.text_input(
                "결과 확인용 비밀번호 (숫자 4자리)",
                type="password",
                max_chars=4,
                placeholder="예: 1234",
                help="나중에 [내 결과 확인] 탭에서 다시 볼 때 사용합니다."
            )

            st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)
            if st.button("다음 화면 (테스트 시작) ➡️", type="primary", use_container_width=True):
                pw_clean = password.strip()
                if not name.strip():
                    st.warning("참여자 이름을 입력해 주세요.")
                elif not (pw_clean.isdigit() and len(pw_clean) == 4):
                    st.warning("결과 확인용 비밀번호는 숫자 4자리(예: 1234)로 입력해 주세요.")
                else:
                    st.session_state.user_info = {
                        "name": name.strip(),
                        "password": pw_clean
                    }
                    st.session_state.step = 2
                    st.session_state.current_q = 0
                    st.session_state.answers = {}
                    st.session_state.is_saved = False
                    st.rerun()

    elif st.session_state.step == 2:
        total_q = len(QUESTIONS)
        curr_idx = st.session_state.current_q
        curr_item = QUESTIONS[curr_idx]

        with st.container(border=True):
            st.progress((curr_idx + 1) / total_q)

            st.markdown(
                f"<div style='display: flex; justify-content: space-between; align-items: center; margin-top: 8px;'>"
                f"<span class='question-badge'>Q{curr_idx + 1}</span>"
                f"<span style='color: #64748b; font-weight: 700; font-size: 0.9rem;'>{curr_idx + 1} / {total_q}</span>"
                f"</div>",
                unsafe_allow_html=True
            )

            st.markdown(f"<div class='question-title'>{curr_item['q']}</div>", unsafe_allow_html=True)

            saved_answer = st.session_state.answers.get(curr_idx, None)
            default_index = 0 if saved_answer == curr_item["a"] else (1 if saved_answer == curr_item["b"] else None)

            selected_opt = st.radio(
                "선택지",
                [curr_item["a"], curr_item["b"]],
                index=default_index,
                key=f"q_radio_{curr_idx}",
                label_visibility="collapsed"
            )

            if selected_opt:
                st.session_state.answers[curr_idx] = selected_opt

            st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)

            col_prev, col_next = st.columns(2)
            with col_prev:
                if st.button("⬅️ 이전 화면", type="secondary", use_container_width=True):
                    if curr_idx > 0:
                        st.session_state.current_q -= 1
                    else:
                        st.session_state.step = 1
                    st.rerun()

            with col_next:
                if curr_idx < total_q - 1:
                    if st.button("다음 화면 ➡️", type="primary", use_container_width=True):
                        if curr_idx not in st.session_state.answers:
                            st.warning("두 가지 보기 중 하나를 먼저 선택해 주세요.")
                        else:
                            st.session_state.current_q += 1
                            st.rerun()
                else:
                    if st.button("🎉 결과 보기", type="primary", use_container_width=True):
                        if len(st.session_state.answers) < total_q:
                            st.error("응답하지 않은 문항이 있습니다. [이전 화면] 버튼으로 확인해 주세요.")
                        elif not st.session_state.is_saved:
                            st.session_state.is_saved = True
                            scores = {"E": 0, "I": 0, "S": 0, "N": 0, "T": 0, "F": 0, "J": 0, "P": 0}
                            for idx, item in enumerate(QUESTIONS):
                                ans = st.session_state.answers[idx]
                                if ans == item["a"]:
                                    scores[item["type_a"]] += 1
                                else:
                                    scores[item["type_b"]] += 1

                            final_mbti = (
                                f"{'E' if scores['E'] >= scores['I'] else 'I'}"
                                f"{'S' if scores['S'] >= scores['N'] else 'N'}"
                                f"{'T' if scores['T'] >= scores['F'] else 'F'}"
                                f"{'J' if scores['J'] >= scores['P'] else 'P'}"
                            )
                            score_summary = {
                                "EI": f"E {scores['E']} : {scores['I']} I",
                                "SN": f"S {scores['S']} : {scores['N']} N",
                                "TF": f"T {scores['T']} : {scores['F']} F",
                                "JP": f"J {scores['J']} : {scores['P']} P"
                            }

                            with st.spinner("결과를 저장하는 중..."):
                                save_result(
                                    st.session_state.user_info["name"],
                                    st.session_state.user_info["password"],
                                    score_summary,
                                    final_mbti
                                )

                            st.session_state.result_mbti = final_mbti
                            st.session_state.result_scores = score_summary
                            st.session_state.step = 3
                            st.rerun()

    elif st.session_state.step == 3:
        user_name = st.session_state.user_info["name"]
        mbti_result = st.session_state.result_mbti
        score_dict = st.session_state.result_scores

        with st.container(border=True):
            st.balloons()
            render_mbti_report(user_name, mbti_result, score_dict)

            with st.expander("🔍 내가 고른 20개 응답 내역 다시보기"):
                for idx, item in enumerate(QUESTIONS):
                    chosen = st.session_state.answers.get(idx, "-")
                    st.markdown(f"**Q{idx + 1}. {item['q']}** → {chosen}")

            st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)
            if st.button("🔄 첫 화면으로 돌아가기", type="secondary", use_container_width=True):
                st.session_state.step = 1
                st.session_state.is_saved = False
                st.rerun()

# ==============================================================================
# TAB 2: 내 결과 확인
# ==============================================================================
with tab2:
    with st.container(border=True):
        st.markdown("#### 🔍 내 테스트 결과 다시보기")
        st.caption("테스트 시작 시 입력했던 이름과 비밀번호(숫자 4자리)를 입력하세요.")

        s_name = st.text_input("참여자 이름", placeholder="예: 홍길동", key="search_name")
        s_pw = st.text_input("비밀번호 (숫자 4자리)", type="password", max_chars=4, placeholder="숫자 4자리", key="search_pw")

        st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)
        if st.button("🔎 내 결과 조회하기", type="primary", use_container_width=True):
            if not s_name.strip() or not s_pw.strip():
                st.warning("이름과 비밀번호를 모두 입력해 주세요.")
            else:
                df_records = load_all_results()
                if not df_records.empty:
                    pw_input = s_pw.strip().zfill(4)
                    matched = df_records[
                        (df_records["참여자 이름"].astype(str).str.strip() == s_name.strip()) &
                        (df_records["비밀번호"].astype(str).str.strip() == pw_input)
                    ]
                    if not matched.empty:
                        rec = matched.iloc[-1]
                        st.markdown("<hr style='margin: 20px 0; border-color: #e2e8f0;'>", unsafe_allow_html=True)
                        saved_scores = {
                            "EI": rec.get("E/I", ""),
                            "SN": rec.get("S/N", ""),
                            "TF": rec.get("T/F", ""),
                            "JP": rec.get("J/P", "")
                        }
                        render_mbti_report(
                            rec["참여자 이름"],
                            rec["최종 MBTI"],
                            saved_scores,
                            rec["검사일시"]
                        )
                    else:
                        st.error("일치하는 결과가 없습니다. 이름과 비밀번호를 다시 확인해 주세요.")
                else:
                    st.info("아직 저장된 테스트 결과가 없습니다.")

# ==============================================================================
# TAB 3: 관리자 대시보드
# ==============================================================================
with tab3:
    ADMIN_PW = st.secrets.get("admin_password", "1234") if hasattr(st, "secrets") else "1234"

    if not st.session_state.admin_auth:
        with st.container(border=True):
            st.markdown("#### 🔐 관리자 대시보드 로그인")
            st.caption("전체 참여 현황과 엑셀 파일 다운로드를 위해 관리자 비밀번호를 입력하세요.")
            admin_input = st.text_input("관리자 비밀번호", type="password", placeholder="비밀번호 입력")
            if st.button("🔓 대시보드 열기", type="primary", use_container_width=True):
                if admin_input == str(ADMIN_PW):
                    st.session_state.admin_auth = True
                    st.rerun()
                else:
                    st.error("관리자 비밀번호가 일치하지 않습니다.")
    else:
        df_all = load_all_results()
        is_gsheet = get_gspread_worksheet() is not None

        with st.container(border=True):
            c_head1, c_head2 = st.columns([3, 1], vertical_alignment="center")
            with c_head1:
                st.markdown("#### 📊 공동체 참여 현황 대시보드")
                status_text = "🟢 Google Sheets + 엑셀(.xlsx) 실시간 연동 중" if is_gsheet else "🔵 엑셀(.xlsx) 저장·관리 모드"
                st.caption(status_text)
            with c_head2:
                if st.button("🔄 새로고침", type="secondary", use_container_width=True):
                    st.rerun()

            m1, m2 = st.columns(2)
            m1.metric("총 참여 인원", f"{len(df_all)}명")
            top_mbti = df_all["최종 MBTI"].mode()[0] if not df_all.empty else "-"
            m2.metric("가장 많은 유형", top_mbti)

        if not df_all.empty:
            with st.container(border=True):
                st.markdown("#### 📈 MBTI 유형별 분포")
                mbti_counts = df_all["최종 MBTI"].value_counts().reset_index()
                mbti_counts.columns = ["MBTI 유형", "인원수"]
                st.bar_chart(mbti_counts.set_index("MBTI 유형"), color="#4f46e5")

                st.markdown("**4대 선호 지표 비율**")
                valid_mbti = df_all["최종 MBTI"].dropna().astype(str)
                total_n = len(valid_mbti)
                if total_n > 0:
                    e_pct = round((valid_mbti.str[0] == "E").sum() / total_n * 100)
                    s_pct = round((valid_mbti.str[1] == "S").sum() / total_n * 100)
                    t_pct = round((valid_mbti.str[2] == "T").sum() / total_n * 100)
                    j_pct = round((valid_mbti.str[3] == "J").sum() / total_n * 100)

                    d1, d2 = st.columns(2)
                    d1.metric("외향(E) vs 내향(I)", f"E {e_pct}%", f"I {100-e_pct}%", delta_color="off")
                    d2.metric("감각(S) vs 직관(N)", f"S {s_pct}%", f"N {100-s_pct}%", delta_color="off")
                    d3, d4 = st.columns(2)
                    d3.metric("사고(T) vs 감정(F)", f"T {t_pct}%", f"F {100-t_pct}%", delta_color="off")
                    d4.metric("판단(J) vs 인식(P)", f"J {j_pct}%", f"P {100-j_pct}%", delta_color="off")

            with st.container(border=True):
                st.markdown("#### 📥 참여자 명단 및 엑셀(.xlsx) 저장")
                search_kw = st.text_input("이름 또는 MBTI 검색", placeholder="예: 홍길동 또는 ENFP")

                display_df = df_all.copy()
                if search_kw.strip():
                    mask = (
                        display_df["참여자 이름"].astype(str).str.contains(search_kw.strip(), na=False) |
                        display_df["최종 MBTI"].astype(str).str.contains(search_kw.strip().upper(), na=False)
                    )
                    display_df = display_df[mask]

                masked_df = display_df.copy()
                if "비밀번호" in masked_df.columns:
                    masked_df["비밀번호"] = "****"

                st.dataframe(masked_df, use_container_width=True, hide_index=True)

                excel_bytes = convert_df_to_excel(display_df)
                st.download_button(
                    label="📊 전체 결과 엑셀 시트(.xlsx) 생성 및 다운로드",
                    data=excel_bytes,
                    file_name=f"하나님이_지으신_나의_모습_{datetime.now().strftime('%Y%m%d_%H%M')}.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    type="primary",
                    use_container_width=True
                )
        else:
            with st.container(border=True):
                st.info("아직 참여 데이터가 없습니다. 첫 번째 참여자가 테스트를 완료하면 차트와 엑셀(.xlsx) 다운로드 버튼이 활성화됩니다.")

        with st.container(border=True):
            st.markdown("#### 📱 모바일 참여 링크 및 QR 코드")
            share_url = st.text_input("배포된 테스트 URL", value=APP_URL)
            qr_url = f"https://api.qrserver.com/v1/create-qr-code/?size=180x180&data={share_url.strip()}"
            st.image(qr_url, caption="스마트폰 카메라로 스캔하여 바로 참여", width=180)

        if st.button("🔒 관리자 로그아웃", type="secondary", use_container_width=True):
            st.session_state.admin_auth = False
            st.rerun()
