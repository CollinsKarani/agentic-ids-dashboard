import streamlit as st
import pandas as pd
import plotly.express as px
from components.chat.render import render_chat


def render(df, model_df, cm, labels, metrics):
    st.markdown("## 🛑 Detections — Fusion IDS Events")

    # ======================================================
    # SAFETY CHECK
    # ======================================================
    if df is None or df.empty:
        st.warning("No detection data available.")
        return

    # ======================================================
    # FILTER BAR
    # ======================================================
    col1, col2, col3 = st.columns(3)

    with col1:
        attack_filter = st.selectbox(
            "Attack Type",
            options=["All"] + sorted(df["Predicted"].dropna().unique().tolist())
        )

    with col2:
        protocol_filter = st.selectbox(
            "Protocol",
            options=["All"] + sorted(df["protocol"].dropna().unique().tolist())
        )

    with col3:
        byte_filter = st.slider(
            "Minimum Byte Count",
            min_value=0,
            max_value=int(df["byte_count"].max()),
            value=0,
        )

    # ======================================================
    # APPLY FILTERS
    # ======================================================
    filtered = df.copy()

    if attack_filter != "All":
        filtered = filtered[filtered["Predicted"] == attack_filter]

    if protocol_filter != "All":
        filtered = filtered[filtered["protocol"] == protocol_filter]

    filtered = filtered[filtered["byte_count"] >= byte_filter]

    # ======================================================
    # SUMMARY METRICS
    # ======================================================
    st.markdown("### 📊 Summary")

    n1, n2, n3, n4 = st.columns(4)
    n1.metric("Total Events", len(filtered))
    n2.metric("Unique Protocols", filtered["protocol"].nunique())
    n3.metric("Unique Attack Types", filtered["Predicted"].nunique())
    n4.metric("Avg Byte Count", round(filtered["byte_count"].mean(), 2))

    # ======================================================
    # ATTACK DISTRIBUTION (robust fix)
    # ======================================================
    st.markdown("### 📈 Attack Distribution (Filtered)")

    if len(filtered) > 0:
        vc = filtered["Predicted"].value_counts().reset_index()

        # Dynamically detect Pandas output columns
        label_col = vc.columns[0]
        count_col = vc.columns[1]

        attack_counts = vc.rename(columns={
            label_col: "Attack",
            count_col: "Count"
        })

        fig = px.bar(
            attack_counts,
            x="Attack",
            y="Count",
            color="Attack",
            title="Detected Attacks by Frequency",
            color_discrete_sequence=px.colors.qualitative.Bold,
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No events match the current filters.")

    # ======================================================
    # EVENTS TABLE
    # ======================================================
    st.markdown("### 📋 Events Table")
    table = filtered.reset_index(drop=True)

    st.dataframe(table.head(500), use_container_width=True)

    # ======================================================
    # EVENT DETAILS
    # ======================================================
    st.markdown("### 🔍 Event Details")

    if len(table) > 0:
        selected_row = st.number_input(
            "Select Row",
            min_value=0,
            max_value=len(table) - 1,
            step=1,
            value=0,
        )
        event = table.iloc[selected_row]
        st.json(event.to_dict())
    else:
        event = None
        st.info("No events available.")

    # ======================================================
    # AI ASSISTANT
    # ======================================================
    st.markdown("---")
    st.markdown("### 🤖 AI Analyst Assistant")

    render_chat(
        section_id="detections_page",
        context_page="detections",
        context_data={
            "event_count": len(filtered),
            "attack_distribution": attack_counts.to_dict() if len(filtered) > 0 else {},
            "selected_event": event.to_dict() if event is not None else None,
            "metrics": metrics,
        },
    )
