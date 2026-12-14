import streamlit as st
import requests
import uuid

API_URL = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="MediCare Plus — AI Assistant",
    page_icon="🏥",
    layout="centered"
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400;500;600&family=DM+Serif+Display&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

.stApp {
    background: #f0f4f8;
}

.header-block {
    background: linear-gradient(135deg, #0a4f6e 0%, #0d7ea8 100%);
    border-radius: 16px;
    padding: 24px 28px;
    margin-bottom: 20px;
    display: flex;
    align-items: center;
    gap: 16px;
    box-shadow: 0 4px 20px rgba(10, 79, 110, 0.25);
}

.header-title {
    font-family: 'DM Serif Display', serif;
    font-size: 26px;
    color: white;
    margin: 0;
    line-height: 1.2;
}

.header-sub {
    font-size: 13px;
    color: rgba(255,255,255,0.75);
    margin: 4px 0 0;
}

.mode-badge {
    display: inline-block;
    padding: 4px 12px;
    border-radius: 20px;
    font-size: 12px;
    font-weight: 500;
    margin-bottom: 12px;
}

.mode-chat {
    background: #e0f2fe;
    color: #0369a1;
}

.mode-booking {
    background: #fef9c3;
    color: #854d0e;
}

.chat-container {
    background: white;
    border-radius: 16px;
    padding: 20px;
    margin-bottom: 16px;
    min-height: 400px;
    max-height: 500px;
    overflow-y: auto;
    box-shadow: 0 2px 12px rgba(0,0,0,0.06);
}

.msg-user {
    display: flex;
    justify-content: flex-end;
    margin: 10px 0;
}

.msg-bot {
    display: flex;
    justify-content: flex-start;
    margin: 10px 0;
}

.bubble-user {
    background: #0d7ea8;
    color: white;
    padding: 10px 16px;
    border-radius: 18px 18px 4px 18px;
    max-width: 75%;
    font-size: 14px;
    line-height: 1.5;
}

.bubble-bot {
    background: #f1f5f9;
    color: #1e293b;
    padding: 10px 16px;
    border-radius: 18px 18px 18px 4px;
    max-width: 75%;
    font-size: 14px;
    line-height: 1.5;
}

.bubble-bot.blocked {
    background: #fff7ed;
    border-left: 3px solid #f97316;
}

.source-tag {
    font-size: 11px;
    color: #94a3b8;
    margin-top: 6px;
    padding: 4px 8px;
    background: #f8fafc;
    border-radius: 6px;
    border: 1px solid #e2e8f0;
}

.avatar-bot {
    width: 32px;
    height: 32px;
    background: linear-gradient(135deg, #0a4f6e, #0d7ea8);
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 14px;
    margin-right: 8px;
    flex-shrink: 0;
}

.stTextInput > div > div > input {
    border-radius: 12px;
    border: 1.5px solid #e2e8f0;
    padding: 12px 16px;
    font-family: 'DM Sans', sans-serif;
    font-size: 14px;
    background: white;
}

.stTextInput > div > div > input:focus {
    border-color: #0d7ea8;
    box-shadow: 0 0 0 3px rgba(13, 126, 168, 0.1);
}

.stButton > button {
    border-radius: 12px;
    font-family: 'DM Sans', sans-serif;
    font-weight: 500;
    font-size: 14px;
    padding: 10px 20px;
    transition: all 0.2s;
}

.tip-box {
    background: #f0fdf4;
    border: 1px solid #bbf7d0;
    border-radius: 12px;
    padding: 12px 16px;
    font-size: 12px;
    color: #166534;
    margin-bottom: 16px;
}
</style>
""", unsafe_allow_html=True)

# --- Session State Init ---
if "messages" not in st.session_state:
    st.session_state.messages = []
if "mode" not in st.session_state:
    st.session_state.mode = "chat"
if "session_id" not in st.session_state:
    st.session_state.session_id = None

# --- Header ---
st.markdown("""
<div class="header-block">
    <div style="font-size:40px;">🏥</div>
    <div>
        <p class="header-title">MediCare Plus</p>
        <p class="header-sub">AI Hospital Assistant — Available 24/7</p>
    </div>
</div>
""", unsafe_allow_html=True)

# --- Mode Badge ---
if st.session_state.mode == "chat":
    st.markdown('<span class="mode-badge mode-chat">💬 Chat Mode</span>', unsafe_allow_html=True)
else:
    st.markdown('<span class="mode-badge mode-booking">📅 Booking Mode — follow the steps to complete your appointment</span>', unsafe_allow_html=True)

# --- Chat Display ---
# --- Chat Display ---

# --- Chat Display ---
chat_html = '<div class="chat-container">'

if not st.session_state.messages:
    chat_html += """
    <div style="text-align:center; padding: 60px 20px; color: #94a3b8;">
        <div style="font-size:48px; margin-bottom:12px;">👋</div>
        <p style="font-size:15px; font-weight:500; color:#64748b;">Hello! I'm your MediCare Plus assistant.</p>
        <p style="font-size:13px;">Ask me about doctors, departments, appointments, or insurance.</p>
    </div>
    """
else:
    for msg in st.session_state.messages:
        content = msg["content"].replace("\n", "<br>")
        if msg["role"] == "user":
            chat_html += f'<div class="msg-user"><div class="bubble-user">{content}</div></div>'
        else:
            blocked_class = "blocked" if msg.get("blocked") else ""
            source_tag = '<div class="source-tag">📄 Answer from hospital document</div>' if msg.get("has_source") else ""
            chat_html += f'<div class="msg-bot"><div class="avatar-bot">🏥</div><div><div class="bubble-bot {blocked_class}">{content}</div>{source_tag}</div></div>'

chat_html += '</div>'
st.markdown(chat_html, unsafe_allow_html=True)



# chat_html += "</div>"
# st.markdown(chat_html, unsafe_allow_html=True)

# --- Tips ---
st.markdown("""
<div class="tip-box">
    💡 Try asking: "What are Dr. Ahmed Raza's hours?" · "Does the hospital accept insurance?" · "Book an appointment"
</div>
""", unsafe_allow_html=True)

# --- Input Row ---
col1, col2, col3 = st.columns([6, 1.5, 1.5])

with col1:
    user_input = st.text_input(
        label="message",
        placeholder="Type your message here...",
        label_visibility="collapsed",
        key="input_box"
    )

with col2:
    send_clicked = st.button("Send 📨", use_container_width=True, type="primary")

with col3:
    if st.session_state.mode == "chat":
        book_clicked = st.button("Book 📅", use_container_width=True)
    else:
        cancel_clicked = st.button("Cancel ✖", use_container_width=True)

# --- Handle Book Appointment Button ---
if st.session_state.mode == "chat" and 'book_clicked' in dir() and book_clicked:
    try:
        res = requests.post(f"{API_URL}/book/start", json={})
        data = res.json()
        st.session_state.session_id = data["session_id"]
        st.session_state.mode = "booking"
        st.session_state.messages.append({
            "role": "assistant",
            "content": data["message"],
            "blocked": False,
            "has_source": False
        })
        st.rerun()
    except Exception as e:
        st.error(f"Could not start booking: {e}")

# --- Handle Cancel Booking ---
if st.session_state.mode == "booking" and 'cancel_clicked' in dir() and cancel_clicked:
    try:
        requests.post(f"{API_URL}/book/cancel", json={"session_id": st.session_state.session_id})
    except:
        pass
    st.session_state.mode = "chat"
    st.session_state.session_id = None
    st.session_state.messages.append({
        "role": "assistant",
        "content": "Booking cancelled. How else can I help you?",
        "blocked": False,
        "has_source": False
    })
    st.rerun()

# --- Handle Send ---
if send_clicked and user_input.strip():
    st.session_state.messages.append({
        "role": "user",
        "content": user_input.strip()
    })

    # Check if user wants to book via chat
    # booking_triggers = ["book", "appointment", "schedule", "reserve"]
    booking_triggers = [
        "book", "appointment", "schedule", "reserve",
        "see a doctor", "visit", "want to meet", "consult",
        "i need a doctor", "make an appointment", "fix an appointment",
        "set up an appointment", "i want to see"
    ]
    if st.session_state.mode == "chat" and any(t in user_input.lower() for t in booking_triggers):
        try:
            res = requests.post(f"{API_URL}/book/start", json={})
            data = res.json()
            st.session_state.session_id = data["session_id"]
            st.session_state.mode = "booking"
            st.session_state.messages.append({
                "role": "assistant",
                "content": data["message"],
                "blocked": False,
                "has_source": False
            })
        except Exception as e:
            st.session_state.messages.append({
                "role": "assistant",
                "content": f"Sorry, I couldn't start the booking process. Please try again.",
                "blocked": True,
                "has_source": False
            })

    elif st.session_state.mode == "booking":
        try:
            res = requests.post(f"{API_URL}/book/process", json={
                "session_id": st.session_state.session_id,
                "user_input": user_input.strip()
            })
            data = res.json()
            st.session_state.messages.append({
                "role": "assistant",
                "content": data["message"],
                "blocked": False,
                "has_source": False
            })
            if data.get("done"):
                st.session_state.mode = "chat"
                st.session_state.session_id = None
        except Exception as e:
            st.session_state.messages.append({
                "role": "assistant",
                "content": "Something went wrong. Please try again.",
                "blocked": True,
                "has_source": False
            })

    else:
        try:
            history = [
                {"role": m["role"], "content": m["content"]}
                for m in st.session_state.messages[:-1]
            ]
            res = requests.post(f"{API_URL}/chat", json={
                "query": user_input.strip(),
                "chat_history": history
            })
            data = res.json()
            st.session_state.messages.append({
                "role": "assistant",
                "content": data.get("answer", "Sorry, I couldn't process that."),
                "blocked": data.get("blocked", False),
                "has_source": len(data.get("source_chunks", [])) > 0
            })
        except Exception as e:
            st.session_state.messages.append({
                "role": "assistant",
                "content": "I'm having trouble connecting. Please try again.",
                "blocked": True,
                "has_source": False
            })

    st.rerun()

# --- Clear Chat ---
st.markdown("<br>", unsafe_allow_html=True)
if st.button("🗑️ Clear Chat", use_container_width=False):
    st.session_state.messages = []
    st.session_state.mode = "chat"
    st.session_state.session_id = None
    st.rerun()