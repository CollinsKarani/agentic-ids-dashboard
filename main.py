#!/usr/bin/env python3
import streamlit as st

from utils.data_loader import (
    load_fusion_data,
    load_model_results,
    load_confusion_matrix,
    parse_fusion_log,
)

from components.nav import render_sidebar
from components.overview.render import render as render_overview
from components.detections.render import render as render_detections
from components.maps.render import render as render_maps
from components.threat_intel.render import render as render_threat_intel
from components.hunt.render import render as render_hunt
from components.agent_panel.render import render as render_agent_panel


def main():
    st.set_page_config(
        page_title="Fusion IDS Dashboard",
        page_icon="🧠",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    section = render_sidebar()

    # Core data
    df = load_fusion_data()
    model_df = load_model_results()
    cm, labels = load_confusion_matrix()
    acc_log, prec_log, rec_log, f1_log = parse_fusion_log()
    metrics = {
        "acc": acc_log,
        "prec": prec_log,
        "rec": rec_log,
        "f1": f1_log,
    }

    if section == "Overview":
        render_overview(df, cm, labels, metrics)

    elif section == "Detections":
        render_detections(df, model_df, cm, labels, metrics)

    elif section == "Maps":
        render_maps(df)

    elif section == "Threat Intel":
        render_threat_intel(df)

    elif section == "Hunt":
        render_hunt(df)

    elif section == "Agentic AI":
        render_agent_panel(df)


if __name__ == "__main__":
    main()
