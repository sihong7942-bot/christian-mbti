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
        "ministry": "양육·제자훈련 커리
