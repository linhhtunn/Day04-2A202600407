import streamlit as st
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage

from agent import SYSTEM_PROMPT, graph


st.set_page_config(
    page_title="TravelBuddy",
    page_icon="✈️",
    layout="centered",
    initial_sidebar_state="collapsed",
)


CUSTOM_CSS = """
<style>
    .stApp {
        background: radial-gradient(circle at top left, #fff7fb 0%, #ffeef7 35%, #fffdfd 100%);
    }

    header[data-testid="stHeader"] {
        background: transparent;
    }

    .block-container {
        padding-top: 1rem;
        padding-bottom: 1rem;
        max-width: 820px;
    }

    .travel-shell {
        border: 1px solid rgba(247, 170, 201, 0.55);
        border-radius: 28px;
        background: rgba(255, 255, 255, 0.9);
        box-shadow: 0 20px 50px rgba(255, 153, 191, 0.12);
        overflow: hidden;
    }

    .travel-header {
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding: 18px 22px;
        background: linear-gradient(180deg, #ffd9e8 0%, #ffe9f2 100%);
        border-bottom: 1px solid rgba(247, 170, 201, 0.45);
    }

    .travel-brand {
        display: flex;
        align-items: center;
        gap: 14px;
    }

    .brand-icon {
        width: 44px;
        height: 44px;
        border-radius: 50%;
        background: #ff8ab5;
        color: white;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 20px;
        box-shadow: 0 8px 18px rgba(255, 138, 181, 0.35);
    }

    .brand-title {
        font-size: 28px;
        font-weight: 800;
        color: #1f2937;
        line-height: 1.05;
    }

    .brand-subtitle {
        font-size: 13px;
        color: #6b7280;
        margin-top: 4px;
    }

    .menu-icon {
        color: #374151;
        font-size: 28px;
        line-height: 1;
        padding-right: 4px;
    }

    .hero-welcome {
        margin: 22px 22px 10px;
        display: flex;
        gap: 14px;
        align-items: flex-start;
    }

    .hero-avatar {
        width: 38px;
        height: 38px;
        border-radius: 50%;
        background: #ffa4c5;
        color: white;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 18px;
        flex-shrink: 0;
        box-shadow: 0 8px 18px rgba(255, 138, 181, 0.26);
    }

    .hero-card {
        border: 1px solid rgba(247, 170, 201, 0.65);
        border-radius: 18px;
        padding: 16px 18px;
        background: white;
        box-shadow: 0 10px 20px rgba(255, 153, 191, 0.10);
        color: #334155;
        font-size: 16px;
        line-height: 1.65;
    }

    .quick-title {
        margin: 18px 22px 10px;
        color: #6b7280;
        font-size: 14px;
        font-weight: 600;
    }

    .quick-grid {
        display: flex;
        flex-wrap: wrap;
        gap: 10px;
        margin: 0 22px 18px;
    }

    .quick-chip {
        border: 1px solid #f3b6d0;
        border-radius: 999px;
        padding: 10px 14px;
        background: white;
        color: #374151;
        font-weight: 600;
        font-size: 14px;
        box-shadow: 0 8px 18px rgba(255, 153, 191, 0.06);
    }

    .quick-chip:hover {
        border-color: #ff87b2;
        color: #be185d;
    }

    .chat-area {
        margin: 0 18px;
        padding: 8px 4px 18px;
        min-height: 420px;
        max-height: 560px;
        overflow-y: auto;
    }

    .chat-row {
        display: flex;
        gap: 12px;
        margin: 14px 0;
        align-items: flex-start;
    }

    .chat-row.assistant {
        justify-content: flex-start;
    }

    .chat-row.user {
        justify-content: flex-end;
    }

    .chat-meta {
        display: flex;
        align-items: flex-end;
        gap: 10px;
    }

    .chat-meta.user {
        justify-content: flex-end;
    }

    .chat-stack {
        display: flex;
        flex-direction: column;
        align-items: flex-end;
        gap: 4px;
    }

    .bubble {
        max-width: 78%;
        padding: 14px 16px;
        border-radius: 18px;
        border: 1px solid rgba(247, 170, 201, 0.55);
        background: white;
        color: #334155;
        line-height: 1.6;
        box-shadow: 0 6px 16px rgba(255, 153, 191, 0.08);
        white-space: pre-wrap;
    }

    .bubble.user {
        background: linear-gradient(180deg, #ff6aa9 0%, #ff4f93 100%);
        border-color: rgba(255, 82, 145, 0.8);
        color: white;
        border-top-right-radius: 6px;
        box-shadow: 0 10px 20px rgba(255, 82, 145, 0.22);
    }

    .bubble.assistant {
        background: white;
    }

    .bubble-time {
        font-size: 12px;
        color: #94a3b8;
        margin-top: 0;
        margin-left: 0;
        text-align: right;
    }

    .bubble-time.user {
        padding-right: 52px;
    }

    .user-avatar {
        width: 34px;
        height: 34px;
        border-radius: 50%;
        background: #ff2f7d;
        color: white;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 18px;
        flex-shrink: 0;
        box-shadow: 0 8px 18px rgba(255, 47, 125, 0.28);
    }

    .assistant-avatar {
        width: 34px;
        height: 34px;
        border-radius: 50%;
        background: #ffa4c5;
        color: white;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 16px;
        flex-shrink: 0;
        box-shadow: 0 8px 18px rgba(255, 138, 181, 0.18);
    }

    .footer-note {
        font-size: 12px;
        color: #94a3b8;
        margin: 8px 22px 0;
    }

    div[data-testid="stForm"] {
        border-top: 1px solid rgba(247, 170, 201, 0.55);
        padding-top: 12px;
        margin-top: 6px;
    }

    div[data-testid="stTextInput"] input {
        border-radius: 999px !important;
        border: 1px solid #f3b6d0 !important;
        padding: 14px 18px !important;
        background: white !important;
    }

    .send-btn button {
        border-radius: 999px !important;
        background: #ff8ab5 !important;
        color: white !important;
        border: none !important;
    }
</style>
"""


WELCOME_TEXT = (
    "Xin chào! Tôi là TravelBuddy - trợ lý du lịch thông minh của bạn. Tôi có thể giúp bạn lên kế hoạch chuyến đi, "
    "tìm kiếm địa điểm du lịch, gợi ý lịch trình và nhiều thứ khác. Bạn muốn đi du lịch ở đâu? 🌍 ✈️"
)

QUICK_PROMPTS = [
    ("Địa điểm nổi tiếng", "Gợi ý vài địa điểm du lịch nổi tiếng ở Việt Nam"),
    ("Lịch trình 3 ngày", "Tạo giúp tôi lịch trình du lịch 3 ngày"),
    ("Du lịch tiết kiệm", "Gợi ý chuyến đi tiết kiệm trong ngân sách 5 triệu"),
    ("Thông tin visa", "Cho tôi biết thông tin visa du lịch cơ bản"),
]


if "messages" not in st.session_state:
    st.session_state.messages = []

if "pending_prompt" not in st.session_state:
    st.session_state.pending_prompt = None

if not st.session_state.messages:
    st.session_state.messages.append({"role": "assistant", "content": WELCOME_TEXT})

st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

st.markdown(
    """
    <div class="travel-shell">
        <div class="travel-header">
            <div class="travel-brand">
                <div class="brand-icon">✦</div>
                <div>
                    <div class="brand-title">TravelBuddy</div>
                    <div class="brand-subtitle">Trợ lý Du lịch Thông minh</div>
                </div>
            </div>
            <div class="menu-icon">☰</div>
        </div>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    f"""
    <div class="hero-welcome">
        <div class="hero-avatar">🤖</div>
        <div class="hero-card">{WELCOME_TEXT}</div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown('<div class="quick-title">Gợi ý nhanh:</div>', unsafe_allow_html=True)
quick_cols = st.columns(4)
for column, (label, prompt) in zip(quick_cols, QUICK_PROMPTS):
    with column:
        if st.button(label, key=f"quick_{label}", use_container_width=True):
            st.session_state.pending_prompt = prompt

st.markdown('<div class="chat-area">', unsafe_allow_html=True)
for message in st.session_state.messages[1:]:
    role = message["role"]
    content = message["content"]
    is_user = role == "user"
    row_class = "user" if is_user else "assistant"
    bubble_class = "user" if is_user else "assistant"
    avatar = "👤" if is_user else "🤖"
    time_text = "10:00" if not is_user else "16:12"
    if is_user:
        st.markdown(
            f"""
            <div class="chat-row {row_class}">
                <div class="chat-meta user">
                    <div class="chat-stack">
                        <div class="bubble {bubble_class}">{content}</div>
                        <div class="bubble-time user">{time_text}</div>
                    </div>
                    <div class="user-avatar">{avatar}</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        continue

    st.markdown(
        f"""
        <div class="chat-row {row_class}">
            <div class="assistant-avatar">{avatar}</div>
            <div class="chat-stack" style="align-items:flex-start;">
                <div class="bubble {bubble_class}">{content}</div>
                <div class="bubble-time">{time_text}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
st.markdown("</div>", unsafe_allow_html=True)


def submit_user_message(user_text: str) -> None:
    st.session_state.messages.append({"role": "user", "content": user_text})

    langchain_messages = []
    for message in st.session_state.messages:
        if message["role"] == "user":
            langchain_messages.append(HumanMessage(content=message["content"]))
        else:
            langchain_messages.append(AIMessage(content=message["content"]))

    try:
        result = graph.invoke({"messages": langchain_messages})
        final_message = result["messages"][-1]
        st.session_state.messages.append({"role": "assistant", "content": final_message.content})
    except Exception as exc:
        st.session_state.messages.append(
            {
                "role": "assistant",
                "content": f"TravelBuddy gặp lỗi khi xử lý yêu cầu của bạn: {exc}",
            }
        )


with st.form("chat_form", clear_on_submit=True):
    user_input = st.text_input("", placeholder="Nhập câu hỏi của bạn...", label_visibility="collapsed")
    submitted = st.form_submit_button("➤", use_container_width=False)

if st.session_state.pending_prompt:
    submit_user_message(st.session_state.pending_prompt)
    st.session_state.pending_prompt = None
    st.rerun()

if submitted and user_input.strip():
    submit_user_message(user_input.strip())
    st.rerun()

st.markdown('<div class="footer-note">Mẹo: bạn có thể bấm một gợi ý nhanh hoặc nhập yêu cầu du lịch trực tiếp ở dưới.</div>', unsafe_allow_html=True)
st.markdown("</div>", unsafe_allow_html=True)
