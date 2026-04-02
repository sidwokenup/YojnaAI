import requests
import json
from pathlib import Path
import sys

BASE_DIR = Path("data/raw")
BASE_DIR.mkdir(parents=True, exist_ok=True)

API_BASE = "https://api.data.gov.in/resource"

# 🔴 PUT YOUR API KEY HERE
API_KEY = "579b464db66ec23bdd000001dbfbb8a22f83436e781160640e2ebed3"

HEADERS = {
    "User-Agent": "Mozilla/5.0",
    "Accept": "application/json"
}

def fetch_dataset(resource_id, limit=100):
    url = f"{API_BASE}/{resource_id}"

    params = {
        "api-key": API_KEY,
        "format": "json",
        "offset": 0,
        "limit": limit
    }

    print(f"🔍 Requesting: {url}")
    r = requests.get(url, headers=HEADERS, params=params, timeout=30)

    print(f"📡 Status Code: {r.status_code}")

    if r.status_code != 200:
        print("❌ API Error Response:\n", r.text)
        raise Exception("API Request Failed")

    return r.json()

def save_dataset(data, filename):
    path = BASE_DIR / filename
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    print(f"✅ Saved → {path.resolve()}")

def main():
    if len(sys.argv) != 3:
        print("Usage: python data_gov_harvester.py <resource_id> <output.json>")
        return

    rid = sys.argv[1]
    out = sys.argv[2]

    data = fetch_dataset(rid)
    save_dataset(data, out)

if __name__ == "__main__":
    main()
