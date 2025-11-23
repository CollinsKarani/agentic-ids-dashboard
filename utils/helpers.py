#utiles/herlpers.py
import re
import pandas as pd
import numpy as np

def parse_log_metrics(log_path):
    """Parse accuracy metrics from log files"""
    try:
        with open(log_path, "r") as f:
            text = f.read()
        acc = float(re.search(r"Acc=([\d.]+)", text).group(1))
        prec = float(re.search(r"Prec=([\d.]+)", text).group(1))
        rec = float(re.search(r"Rec=([\d.]+)", text).group(1))
        f1 = float(re.search(r"F1=([\d.]+)", text).group(1))
        return acc, prec, rec, f1
    except Exception:
        return None, None, None, None
