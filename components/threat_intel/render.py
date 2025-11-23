import streamlit as st
import plotly.express as px
import pandas as pd

from config.constants import mitre_mapping
from styles.plotting import style_plot
from components.chat.render import render_chat


# ============================
#  PANEL 1 — PORT ANALYSIS
# ============================

def _port_panel(df):
    st.markdown("### 🔌 Port Category Analysis")

    needed_cols = [
        "dst_port_well_known",
        "dst_port_registered",
        "dst_port_null"
    ]

    for c in needed_cols:
        if c not in df.columns:
            st.info("Port category columns missing from dataset.")
            return

    port_data = {
        "Port Type": ["Well-Known", "Registered", "Null"],
        "Attack Count": [
            df["dst_port_well_known"].sum(),
            df["dst_port_registered"].sum(),
            df["dst_port_null"].sum(),
        ],
    }

    port_df = pd.DataFrame(port_data)

    fig = px.bar(
        port_df,
        x="Port Type",
        y="Attack Count",
        color="Attack Count",
        color_continuous_scale="Viridis",
        title="Attack Distribution by Port Category",
        text_auto=True,
    )
    st.plotly_chart(style_plot(fig), use_container_width=True)


# ============================
#  PANEL 2 — PROTOCOL ANALYSIS
# ============================

def _protocol_panel(df):
    st.markdown("### 📡 Protocol Analysis")

    if "protocol" not in df.columns:
        st.info("No protocol column available.")
        return

    protocol_counts = (
        df["protocol"]
        .value_counts()
        .reset_index()
    )
    protocol_counts.columns = ["Protocol", "Count"]

    fig = px.pie(
        protocol_counts,
        names="Protocol",
        values="Count",
        title="Attack Distribution by Protocol",
        color_discrete_sequence=px.colors.sequential.Rainbow,
    )

    st.plotly_chart(style_plot(fig), use_container_width=True)


# ============================
#  PANEL 3 — TRAFFIC ANALYSIS
# ============================

def _traffic_panel(df):
    st.markdown("### 🚦 Traffic Volume Analysis")

    if "byte_count" not in df.columns:
        st.info("byte_count missing in dataset.")
        return

    attack_col = "attack_type" if "attack_type" in df.columns else None

    fig = px.histogram(
        df,
        x="byte_count",
        color=attack_col,
        title="Byte Count Distribution by Attack Type",
        nbins=60,
        log_y=True,
    )

    st.plotly_chart(style_plot(fig), use_container_width=True)


# ============================
#  PANEL 4 — MITRE ATT&CK
# ============================

def _mitre_panel(df):
    st.markdown("### 🎯 MITRE ATT&CK Technique Mapping")

    if "attack_type" not in df.columns:
        st.info("Need 'attack_type' in dataset.")
        return

    rows = []
    for attack in df["attack_type"].unique():
        if attack in mitre_mapping:
            count = len(df[df["attack_type"] == attack])
            entry = mitre_mapping[attack]
            rows.append({
                "Attack Type": attack,
                "MITRE Technique": entry["technique"],
                "Tactic": entry["tactic"],
                "Severity": entry["severity"],
                "Count": count,
                "Threat Score": entry["severity"] * count,
            })

    if not rows:
        st.info("No MITRE entries mapped.")
        return

    tdf = pd.DataFrame(rows).sort_values("Threat Score", ascending=False)

    fig = px.bar(
        tdf.head(12),
        x="Threat Score",
        y="Attack Type",
        color="Severity",
        orientation="h",
        title="Top Threats (MITRE Severity Score)",
        color_continuous_scale="RdYlGn_r",
    )

    st.plotly_chart(style_plot(fig), use_container_width=True)

    st.dataframe(tdf, use_container_width=True)


# ============================
#  PANEL 5 — GEOGRAPHIC ANALYSIS
# ============================

def _geo_panel(df):
    st.markdown("### 🌍 Geographic Attack Analysis")

    if "Lat" not in df.columns or "Long" not in df.columns:
        st.info("Geo enrichment missing (Lat/Long not found).")
        return

    geo_df = df.dropna(subset=["Lat", "Long"])
    if geo_df.empty:
        st.info("No geolocated events.")
        return

    fig = px.density_mapbox(
        geo_df,
        lat="Lat",
        lon="Long",
        z="byte_count" if "byte_count" in df else None,
        radius=10,
        zoom=1,
        mapbox_style="carto-positron",
        color_continuous_scale="Viridis",
        title="Global Attack Density Heatmap",
    )

    st.plotly_chart(style_plot(fig), use_container_width=True)


# ============================
#  PANEL 6 — MITRE BY COUNTRY
# ============================

def _mitre_country_panel(df):
    st.markdown("### 🗺 MITRE ATT&CK by Country")

    if "country" not in df.columns or "attack_type" not in df.columns:
        st.info("Need country + attack_type columns.")
        return

    rows = []
    for (country, attack), group in df.groupby(["country", "attack_type"]):
        if country is None:
            continue

        mitre = mitre_mapping.get(attack)
        if not mitre:
            continue

        count = len(group)
        threat_score = count * mitre["severity"]

        rows.append({
            "Country": country,
            "Attack Type": attack,
            "Technique": mitre["technique"],
            "Tactic": mitre["tactic"],
            "Count": count,
            "Severity": mitre["severity"],
            "Threat Score": threat_score,
        })

    if not rows:
        st.info("No MITRE-mapped events found.")
        return

    tdf = pd.DataFrame(rows).sort_values("Threat Score", ascending=False)

    # Top countries aggregated
    agg = (
        tdf.groupby("Country")["Threat Score"]
        .sum()
        .reset_index()
        .sort_values("Threat Score", ascending=False)
        .head(20)
    )

    fig = px.bar(
        agg,
        x="Country",
        y="Threat Score",
        title="Countries Ranked by MITRE Threat Score",
        color="Threat Score",
        color_continuous_scale="RdBu",
    )

    st.plotly_chart(style_plot(fig), use_container_width=True)

    st.markdown("#### Country/Attack Breakdown")
    st.dataframe(tdf.head(300), use_container_width=True)


# ============================
#  MAIN RENDER FUNCTION
# ============================

def render(df):
    st.title("🧠 Threat Intelligence Dashboard")

    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs(
        [
            "Port Analysis",
            "Protocol Analysis",
            "Traffic Analysis",
            "MITRE ATT&CK",
            "Geographic Analysis",
            "MITRE by Country",
        ]
    )

    with tab1:
        _port_panel(df)

    with tab2:
        _protocol_panel(df)

    with tab3:
        _traffic_panel(df)

    with tab4:
        _mitre_panel(df)

    with tab5:
        _geo_panel(df)

    with tab6:
        _mitre_country_panel(df)

    # Agentic assistant sidebar for Threat Intel
    render_chat(
        section_id="threat_intel",
        section_type="threat_intel",
        df=df,
    )
