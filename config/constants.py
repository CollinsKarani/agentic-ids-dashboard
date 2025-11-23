#config/constants.py
# Label mapping
label_map = {
    0: "ACKScan", 1: "DDoS", 2: "ICMP Backscatter", 3: "ICMP Scan",
    4: "NullScan", 5: "PortScan", 6: "TCP Backscatter",
    7: "UDP Flood", 8: "Other"
}

# MITRE ATT&CK mapping
mitre_mapping = {
    "PortScan": {"technique": "T1046", "severity": 7, "tactic": "Discovery"},
    "DDoS": {"technique": "T1498", "severity": 9, "tactic": "Impact"},
    "UDP Flood": {"technique": "T1498.002", "severity": 8, "tactic": "Impact"},
    "ICMP Scan": {"technique": "T1018", "severity": 5, "tactic": "Discovery"},
    "ACKScan": {"technique": "T1046", "severity": 6, "tactic": "Discovery"},
    "NullScan": {"technique": "T1046", "severity": 6, "tactic": "Discovery"},
    "TCP Backscatter": {"technique": "T1595", "severity": 4, "tactic": "Reconnaissance"},
    "ICMP Backscatter": {"technique": "T1595", "severity": 4, "tactic": "Reconnaissance"},
    "Other": {"technique": "T1595", "severity": 3, "tactic": "Reconnaissance"}
}
