import pandas as pd
from collections import Counter


def build_world_state(df: pd.DataFrame) -> dict:
    """Compute a simple world model from the current fusion dataset."""
    state = {}

    state["total_alerts"] = int(len(df))

    if "Predicted" in df.columns and not df.empty:
        counts = df["Predicted"].value_counts().to_dict()
        state["attack_distribution"] = counts
        top_attack = max(counts, key=counts.get)
        state["top_attack"] = top_attack
    else:
        state["attack_distribution"] = {}
        state["top_attack"] = None

    if "src_ip" in df.columns:
        state["unique_src_ips"] = int(df["src_ip"].nunique())
    else:
        state["unique_src_ips"] = 0

    if "byte_count" in df.columns and not df.empty:
        state["avg_byte_count"] = float(df["byte_count"].mean())
    else:
        state["avg_byte_count"] = None

    return state
