import csv
from urllib.parse import urlparse

MAX_SAMPLES = 10000

phishing = []
legitimate = []

# Read phishing URL strings; never visit them.
with open("phishing_feed.txt", encoding="utf-8") as f:
    for line in f:
        url = line.strip()
        if url.startswith(("http://", "https://")):
            phishing.append(url)

# Read Tranco's rank,domain CSV.
with open("tranco_data/top-1m.csv", encoding="utf-8") as f:
    reader = csv.reader(f)
    for row in reader:
        if len(row) < 2:
            continue
        domain = row[1].strip().lower()
        if domain and "." in domain:
            legitimate.append("https://" + domain)

# Deduplicate and balance the samples.
phishing = list(dict.fromkeys(phishing))[:MAX_SAMPLES]
legitimate = list(dict.fromkeys(legitimate))[:MAX_SAMPLES]

if not phishing or not legitimate:
    raise RuntimeError("One or both datasets are empty. Check downloaded files.")

with open("phishing_urls.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["url", "label"])
    writer.writerows((url, 1) for url in phishing)
    writer.writerows((url, 0) for url in legitimate)

print("Dataset created successfully!")
print("Phishing samples:", len(phishing))
print("Legitimate-domain samples:", len(legitimate))
print("Total samples:", len(phishing) + len(legitimate))
print("Saved as phishing_urls.csv")
