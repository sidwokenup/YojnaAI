import csv
import json
from pathlib import Path

CSV_PATH = Path("data/pages link.csv")
JSON_PATH = Path("data/scheme_urls.json")

def convert_csv_to_json():
    if not CSV_PATH.exists():
        print(f"❌ CSV file not found: {CSV_PATH}")
        return

    urls = []
    with open(CSV_PATH, "r", encoding="utf-8") as f:
        # Check if the file has a header. Based on tool output: "Pages link"
        # We can just read all lines and filter for valid URLs
        for line in f:
            line = line.strip()
            if line.startswith("http"):
                urls.append(line)
            # Handle potential CSV quoting if necessary, but simple line reading works for simple lists
            # If using csv module:
            # reader = csv.reader(f)
            # for row in reader:
            #     if row and row[0].startswith("http"):
            #         urls.append(row[0])

    # De-duplicate just in case
    urls = sorted(list(set(urls)))
    
    with open(JSON_PATH, "w", encoding="utf-8") as f:
        json.dump(urls, f, indent=2)
        
    print(f"✅ Converted {len(urls)} URLs from CSV to {JSON_PATH}")

if __name__ == "__main__":
    convert_csv_to_json()
