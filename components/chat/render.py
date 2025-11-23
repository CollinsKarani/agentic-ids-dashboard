import streamlit as st
from agents.assistant import IDSAssistant


def _init_chat_state(section_id):
    """Ensure Streamlit session state exists for this chat section."""
    chat_key = f"chat_{section_id}"

    if chat_key not in st.session_state:
        st.session_state[chat_key] = {
            "open": False,
            "history": [],
            "assistant": IDSAssistant(),
            "last_input": "",
            "generating": False
        }

    return st.session_state[chat_key]


# ==========================================================
#  FLOATING CHAT PANEL (Security Onion style)
# ==========================================================
def render_chat(section_id, section_type=None, **context):
    """
    Universal floating chatbot used on ALL pages.
    Section ID ensures separate chat history per page.
    """
    state = _init_chat_state(section_id)

    # ================ CSS ==================
    st.markdown("""
        <style>
        .ai-btn {
            position: fixed;
            bottom: 25px;
            right: 25px;
            background: #4f46e5;
            color: white;
            width: 55px;
            height: 55px;
            border-radius: 50%;
            font-size: 26px;
            display: flex;
            align-items: center;
            justify-content: center;
            cursor: pointer;
            box-shadow: 0px 4px 12px rgba(0,0,0,0.2);
            z-index: 9999;
        }

        .chat-window {
            position: fixed;
            bottom: 95px;
            right: 25px;
            width: 340px;
            max-height: 430px;
            background: #1E1E1E;
            border-radius: 12px;
            border: 1px solid #444;
            display: flex;
            flex-direction: column;
            overflow: hidden;
            box-shadow: 0px 4px 18px rgba(0,0,0,0.25);
            z-index: 10000;
        }

        .chat-header {
            background: #4f46e5;
            padding: 10px 12px;
            font-weight: bold;
            color: white;
            display: flex;
            justify-content: space-between;
        }

        .chat-messages {
            padding: 10px;
            overflow-y: auto;
            flex: 1;
        }

        .msg-user {
            background: #2a4a7a;
            padding: 8px 12px;
            margin: 6px 0;
            border-radius: 10px;
            margin-left: 25%;
            color: white;
            font-size: 0.85em;
        }

        .msg-ai {
            background: #333;
            padding: 8px 12px;
            margin: 6px 0;
            border-radius: 10px;
            margin-right: 25%;
            color: #eee;
            font-size: 0.85em;
        }

        .chat-input {
            border-top: 1px solid #444;
            padding: 10px;
            background: #1E1E1E;
        }
        </style>
    """, unsafe_allow_html=True)

    # ============== OPEN BUTTON ==============
    if not state["open"]:
        if st.button("💬", key=f"open_{section_id}", help="Ask AI"):
            state["open"] = True
            st.rerun()

    # ============== CHAT WINDOW ==============
    if state["open"]:
        st.markdown('<div class="chat-window">', unsafe_allow_html=True)

        # Header
        left, right = st.columns([5, 1])
        with left:
            st.markdown(
                f'<div class="chat-header">AI Assistant – {section_type or section_id}</div>',
                unsafe_allow_html=True
            )
        with right:
            if st.button("✖", key=f"close_{section_id}"):
                state["open"] = False
                st.rerun()

        # Messages
        st.markdown('<div class="chat-messages">', unsafe_allow_html=True)
        for msg in state["history"]:
            bubble = "msg-user" if msg["role"] == "user" else "msg-ai"
            st.markdown(f'<div class="{bubble}">{msg["content"]}</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

        # Input
        st.markdown('<div class="chat-input">', unsafe_allow_html=True)

        input_key = f"input_{section_id}_{len(state['history'])}"
        user_input = st.text_input(
            "",
            placeholder="Ask about this view.",
            key=input_key,
            label_visibility="collapsed"
        )

        st.markdown('</div>', unsafe_allow_html=True)

        # Process
        if user_input and user_input != state["last_input"]:
            state["history"].append({"role": "user", "content": user_input})
            state["last_input"] = user_input
            state["generating"] = True
            st.rerun()

        # Generate response
        if state["generating"]:
            assistant = state["assistant"]
            ai_reply = assistant.generate_response(
                user_input,
                section_type or section_id,
                context,
                state["history"]
            )
            state["history"].append({"role": "assistant", "content": ai_reply})
            state["generating"] = False
            st.rerun()

        st.markdown('</div>', unsafe_allow_html=True)
