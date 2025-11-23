import streamlit as st
import pandas as pd

from components.chat.render import render_chat


def render(df):
    st.title("🕵️ Hunt — Analyst Pivot Workspace")

    if df.empty:
        st.info("No data available for hunting.")
        render_chat("hunt", section_type="hunt", df=df)
        return

    st.markdown("Use filters below to pivot on suspicious activity, like Security Onion's Hunt interface.")

    col1, col2, col3, col4 = st.columns(4)

    attack_col = "Predicted" if "Predicted" in df.columns else None
    attack_opt = sorted(df[attack_col].dropna().unique()) if attack_col else []
    attack_sel = col1.multiselect("Attack Types", attack_opt, default=[])

    proto_opt = sorted(df["protocol"].dropna().unique()) if "protocol" in df.columns else []
    proto_sel = col2.multiselect("Protocols", proto_opt, default=[])

    src_ip_sub = col3.text_input("Source IP contains")
    dst_ip_sub = col4.text_input("Destination IP contains")

    # Second row: ports + bytes
    col5, col6, col7 = st.columns(3)

    src_port = col5.text_input("Source Port (exact or empty)")
    dst_port = col6.text_input("Destination Port (exact or empty)")

    if "byte_count" in df.columns:
        min_b, max_b = int(df["byte_count"].min()), int(df["byte_count"].max())
        byte_min, byte_max = col7.slider(
            "Byte Count Range",
            min_b,
            max_b,
            (min_b, max_b),
        )
    else:
        byte_min, byte_max = None, None

    # Apply filters
    fdf = df.copy()

    if attack_sel and attack_col:
        fdf = fdf[fdf[attack_col].isin(attack_sel)]

    if proto_sel and "protocol" in fdf.columns:
        fdf = fdf[fdf["protocol"].isin(proto_sel)]

    if src_ip_sub and "src_ip" in fdf.columns:
        fdf = fdf[fdf["src_ip"].astype(str).str.contains(src_ip_sub, na=False)]

    if dst_ip_sub and "dst_ip" in fdf.columns:
        fdf = fdf[fdf["dst_ip"].astype(str).str.contains(dst_ip_sub, na=False)]

    if src_port and "src_port" in fdf.columns:
        fdf = fdf[fdf["src_port"].astype(str) == src_port]

    if dst_port and "dst_port" in fdf.columns:
        fdf = fdf[fdf["dst_port"].astype(str) == dst_port]

    if byte_min is not None and "byte_count" in fdf.columns:
        fdf = fdf[(fdf["byte_count"] >= byte_min) & (fdf["byte_count"] <= byte_max)]

    st.markdown("### Matching Events")
    cols_to_show = [
        c
        for c in [
            "timestamp",
            "src_ip",
            "src_port",
            "dst_ip",
            "dst_port",
            "protocol",
            "Predicted",
            "TrueLabel",
            "byte_count",
        ]
        if c in fdf.columns
    ]
    if cols_to_show:
        hunt_view = fdf[cols_to_show].copy()
    else:
        hunt_view = fdf.head(300)

    st.dataframe(hunt_view.head(500), use_container_width=True, height=450)

    filters = {
        "attack_types": attack_sel,
        "protocols": proto_sel,
        "src_ip_sub": src_ip_sub,
        "dst_ip_sub": dst_ip_sub,
        "src_port": src_port,
        "dst_port": dst_port,
        "byte_range": (byte_min, byte_max),
    }

    render_chat("hunt", section_type="hunt", df=fdf, filters=filters)
