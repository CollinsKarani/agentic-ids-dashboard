import os

BASE = "/mnt/home/karanic/ids"

# Existing paths...
fusion_results = f"{BASE}/fusion_results/fusion_results.csv"
confusion_csv = f"{BASE}/fusion_results/fusion_confusion_matrix.csv"
fusion_log = f"{BASE}/logs/fusion.out"
dataset_path = f"{BASE}/datasets/selected_dataset.csv"
train_dir = f"{BASE}/training_results"
logs_dir = f"{BASE}/logs"

# NEW: GeoLite2 / MaxMind paths
geoip_dir = os.path.join(BASE, "geoip")
geolite2_city = os.path.join(geoip_dir, "GeoLite2-City.mmdb")
geolite2_asn = os.path.join(geoip_dir, "GeoLite2-ASN.mmdb")
