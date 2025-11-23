import streamlit as st


def render_sidebar():
    st.sidebar.title("🔍 Fusion IDS Console")

    section = st.sidebar.radio(
        "Navigation",
        [
            "Overview",
            "Detections",
            "Maps",
            "Threat Intel",
            "Hunt",
            "Agentic AI",
        ],
    )

    st.sidebar.markdown("---")
    st.sidebar.caption("Fusion IDS — ML + Fusion + Agentic AI")

    return section
