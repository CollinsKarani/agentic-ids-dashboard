import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import numpy as np
import pandas as pd

from components.chat.render import render_chat


def render(df, cm, labels, metrics):
    st.title("📊 Overview — Fusion IDS")

    # =======================
    #  TOP METRIC CARDS
    # =======================

    total_alerts = len(df)
    unique_sources = df["src_ip"].nunique() if "src_ip" in df else 0

    top_attack = (
        df["Predicted"].mode()[0]
        if ("Predicted" in df and not df.empty)
        else "None"
    )

    avg_bytes = (
        df["byte_count"].mean()
        if "byte_count" in df else 0
    )

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Alerts", f"{total_alerts:,}")
    col2.metric("Unique Source IPs", f"{unique_sources}")
    col3.metric("Top Attack", top_attack)
    col4.metric("Avg Byte Count", f"{avg_bytes:.1f}")

    st.markdown("---")

    # ========================
    #  ATTACK DISTRIBUTION
    # ========================

    st.subheader("Attack Distribution (Fusion Predictions)")

    if "Predicted" in df:
        attack_counts = df["Predicted"].value_counts().reset_index()
        attack_counts.columns = ["Attack", "Count"]

        fig_dist = px.bar(
            attack_counts,
            x="Attack",
            y="Count",
            color="Attack",
            title="Detected Attacks by Type",
            text_auto=True,
            color_discrete_sequence=px.colors.qualitative.Bold,
        )
        st.plotly_chart(fig_dist, use_container_width=True)

    st.markdown("---")

    # ========================
    #  CONFUSION MATRIX
    # ========================

    st.subheader("Fusion Layer Confusion Matrix")

    if cm is not None and labels is not None:
        fig_cm = go.Figure(
            data=go.Heatmap(
                z=cm,
                x=labels,
                y=labels,
                colorscale="Viridis",
                text=cm,
                texttemplate="%{text}",
            )
        )
        fig_cm.update_layout(
            title="Confusion Matrix",
            xaxis_title="Predicted",
            yaxis_title="Actual",
        )

        st.plotly_chart(fig_cm, use_container_width=True)

    st.markdown("---")

    # ==========================
    #  ALERT TIMELINE
    # ==========================

    st.subheader("Alerts Timeline")

    if "timestamp" in df:
        df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
        hourly = df.groupby(df["timestamp"].dt.floor("H")).size().reset_index(name="Count")

        fig_line = px.line(
            hourly,
            x="timestamp",
            y="Count",
            title="Alerts Over Time",
            markers=True
        )
        st.plotly_chart(fig_line, use_container_width=True)

    st.markdown("---")

    # ==========================
    #  TOP SOURCE IPS
    # ==========================

    st.subheader("Top Source IPs")

    if "src_ip" in df:
        sources = (
            df.groupby("src_ip")
            .size()
            .reset_index(name="Count")
            .sort_values("Count", ascending=False)
            .head(10)
        )
        st.dataframe(sources, use_container_width=True)

    # ==========================
    #  Integrated Chat
    # ==========================

    render_chat(
        section_id="overview",
        section_type="overview",
        context={
            "metrics": metrics,
            "top_attack": top_attack,
            "unique_sources": unique_sources,
            "total_alerts": total_alerts,
        },
    )
