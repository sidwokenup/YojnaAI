import json
from pathlib import Path

RAW_DIR = Path("data/raw")
OUTPUT_FILE = Path("data/processed/schemes_master.json")

def validate_scheme(scheme: dict):
    required_fields = [
        "scheme_name", "domain", "eligibility", "benefits",
        "documents_required", "application_process",
        "official_website", "ministry", "state"
    ]
    for field in required_fields:
        if field not in scheme:
            return False
    return True

def main():
    schemes = []

    for file in RAW_DIR.glob("*.json"):
        if file.name == "scheme_template.json":
            continue

        with open(file, "r", encoding="utf-8") as f:
            data = json.load(f)

            if isinstance(data, list):
                for s in data:
                    if validate_scheme(s):
                        schemes.append(s)
            else:
                if validate_scheme(data):
                    schemes.append(data)

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(schemes, f, indent=2, ensure_ascii=False)

    print(f"✅ {len(schemes)} schemes normalized and saved to {OUTPUT_FILE}")

if __name__ == "__main__":
    main()
