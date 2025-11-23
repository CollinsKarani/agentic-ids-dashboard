import streamlit as st

from agents.world_model import build_world_state
from agents.agent_store import load_recent_decisions
from agents.agent_engine import run_reasoning_cycle
from components.chat.render import render_chat


def render(df):
    st.title("🤖 Agentic AI — Fusion Brain")

    # ===== World model snapshot =====
    st.subheader("World Model Snapshot")
    state = build_world_state(df)
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Alerts", state.get("total_alerts", 0))
    col2.metric("Unique Src IPs", state.get("unique_src_ips", 0))
    col3.metric("Top Attack", state.get("top_attack", "N/A"))
    avg_b = state.get("avg_byte_count")
    col4.metric("Avg Byte Count", f"{avg_b:.1f}" if avg_b is not None else "N/A")

    with st.expander("View full world state JSON"):
        st.json(state)

    st.markdown("---")

    # ===== Recent decisions / audit trail =====
    st.subheader("Recent Agent Decisions (Audit Trail)")

    decisions = load_recent_decisions(limit=20)
    if decisions:
        for d in reversed(decisions):
            title = f"{d.get('time', d.get('timestamp',''))} — {d.get('suggested_action','')}"
            with st.expander(title):
                st.write("Reason:", d.get("reason", ""))
                st.json(d.get("world_state", {}))
    else:
        st.info("No decisions logged yet. Run a reasoning cycle to start the audit trail.")

    st.markdown("---")

    # ===== Run reasoning cycle (sandbox) =====
    st.subheader("Run Reasoning Cycle (Sandbox)")

    st.write(
        "The agent inspects the current world state and **proposes a safe action** "
        "(e.g., tweak threshold, flag pattern) without actually changing the system."
    )

    if st.button("Run Agent Reasoning Now"):
        result = run_reasoning_cycle(df)
        st.success("Reasoning cycle executed (sandbox).")
        st.json(result)

    # Attach AI chat focused on agent behaviour
    render_chat("agent_panel", section_type="agent_panel", world_state=state, decisions=decisions)
