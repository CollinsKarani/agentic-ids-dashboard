#utils/data_loader.py
import streamlit as st
import pandas as pd
import numpy as np
import os
import re
from utils.geo import enrich_with_geo
from config.paths import *
from config.constants import label_map
from utils.helpers import parse_log_metrics

@st.cache_data
def load_model_results():
    models = {
        "rf_gpu": "random_forest.out",
        "xgb_cpu": "xgb.out", 
        "lgbm_gpu": "lgbm.out",
        "knn_gpu": "knn.out",
        "svm_gpu": "svm.out",
    }
    dfs = []
    
    for tag, logname in models.items():
        csv_path = os.path.join(train_dir, f"{tag}_results.csv")
        log_path = os.path.join(logs_dir, logname)
        
        if not os.path.exists(csv_path):
            continue
            
        # Load CSV results
        df = pd.read_csv(csv_path)
        
        # Calculate metrics from CSV
        try:
            mean = df.tail(1)
            acc = float(mean["Acc"].iloc[0]) if "Acc" in mean else np.nan
            prec = float(mean.get("Precision", mean.get("Prec", np.nan)).iloc[0])
            rec = float(mean.get("Recall", mean.get("Rec", np.nan)).iloc[0])
            f1 = float(mean["F1"].iloc[0]) if "F1" in mean else np.nan
        except Exception:
            acc = df["Acc"].mean() if "Acc" in df else np.nan
            prec = df["Precision"].mean() if "Precision" in df else df["Prec"].mean() if "Prec" in df else np.nan
            rec = df["Recall"].mean() if "Recall" in df else df["Rec"].mean() if "Rec" in df else np.nan
            f1 = df["F1"].mean() if "F1" in df else np.nan
        
        # Get metrics from log file
        log_acc, log_prec, log_rec, log_f1 = parse_log_metrics(log_path)
        
        # Create data entry with both CSV and Log metrics
        model_data = {
            "Model": tag.upper(),
            "CSV_Acc": acc * 100,
            "CSV_Prec": prec * 100, 
            "CSV_Rec": rec * 100,
            "CSV_F1": f1 * 100,
            "Log_Acc": log_acc * 100 if log_acc else np.nan,
            "Log_Prec": log_prec * 100 if log_prec else np.nan,
            "Log_Rec": log_rec * 100 if log_rec else np.nan,
            "Log_F1": log_f1 * 100 if log_f1 else np.nan,
        }
        dfs.append(model_data)
    
    return pd.DataFrame(dfs)

@st.cache_data
def load_fusion_data():
    try:
        df_pred = pd.read_csv(fusion_results)
        df_data = pd.read_csv(dataset_path).head(len(df_pred))
        df = df_data.copy()
        df["TrueLabel"] = df_pred["True"].map(label_map)
        df["Predicted"] = df_pred["Pred"].map(label_map)
        # Geo enrichment (IP → country / ASN / Lat / Long)
        if "src_ip" in df.columns:
            df = enrich_with_geo(df, src_col="src_ip")

        return df
    except Exception as e:
        st.error(f"Error loading fusion data: {e}")
        return pd.DataFrame()

@st.cache_data
def parse_fusion_log():
    try:
        with open(fusion_log, "r") as f:
            text = f.read()
        acc = float(re.search(r"Acc=([\d.]+)", text).group(1))
        prec = float(re.search(r"Prec=([\d.]+)", text).group(1))
        rec = float(re.search(r"Rec=([\d.]+)", text).group(1))
        f1 = float(re.search(r"F1=([\d.]+)", text).group(1))
        return acc, prec, rec, f1
    except Exception:
        return None, None, None, None

@st.cache_data
def load_confusion_matrix():
    try:
        if os.path.exists(confusion_csv):
            cm_df = pd.read_csv(confusion_csv)
            cm = cm_df.values
            labels = [label_map[i] for i in range(cm.shape[0])]
            return cm, labels
        else:
            return None, None
    except Exception as e:
        st.error(f"❌ Failed to load confusion matrix: {e}")
        return None, None

@st.cache_data
def load_original_data():
    """Load the original dataset for threat intelligence"""
    try:
        return pd.read_csv(dataset_path)
    except Exception as e:
        st.error(f"Error loading original data: {e}")
        return pd.DataFrame()
