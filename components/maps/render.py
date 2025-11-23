import streamlit as st
import plotly.express as px

from styles.plotting import style_plot
from components.chat.render import render_chat


def render(df):
    st.title("🌍 Maps — Global Attack View")

    if "Lat" not in df.columns or "Long" not in df.columns:
        st.warning("No Lat/Long columns found. Geo enrichment may have failed.")
        render_chat("maps", section_type="maps", df=df)
        return

    geo_df = df.dropna(subset=["Lat", "Long"])
    if geo_df.empty:
        st.warning("No rows with geolocation data.")
        render_chat("maps", section_type="maps", df=df)
        return

    tab1, tab2 = st.tabs(["Scatter Map", "Density / Heat"])

    with tab1:
        st.markdown("#### Detected Attacks (Scatter by Location & ASN)")
        color_col = "Predicted" if "Predicted" in geo_df.columns else None

        fig_scatter = px.scatter_geo(
            geo_df,
            lat="Lat",
            lon="Long",
            color=color_col,
            hover_name="src_ip" if "src_ip" in geo_df.columns else None,
            hover_data=[
                c
                for c in [
                    "dst_ip",
                    "protocol",
                    "byte_count",
                    "country",
                    "asn",
                    "asn_org",
                    "Predicted",
                ]
                if c in geo_df.columns
            ],
            title="Fusion IDS Detections — Global Scatter (with ASN)",
            projection="natural earth",
            opacity=0.7,
        )
        fig_scatter = style_plot(fig_scatter)
        st.plotly_chart(fig_scatter, use_container_width=True)

    with tab2:
        st.markdown("#### Attack Density (Heat Clustering)")

        if "byte_count" not in geo_df.columns:
            geo_df["byte_count"] = 1

        fig_heat = px.density_mapbox(
            geo_df,
            lat="Lat",
            lon="Long",
            z="byte_count",
            radius=12,
            zoom=1,
            mapbox_style="stamen-terrain",
            color_continuous_scale="Viridis",
            title="Global Attack Density Heatmap",
        )
        fig_heat = style_plot(fig_heat)
        st.plotly_chart(fig_heat, use_container_width=True)

    render_chat("maps", section_type="maps", df=geo_df)
