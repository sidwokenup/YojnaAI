import json
import re
from pathlib import Path

# Paths
DATA_DIR = Path("data/processed")
INPUT_FILE = DATA_DIR / "yojna_master.json"
OUTPUT_FILE = DATA_DIR / "yojna_master_cleaned.json"

# Known section headers to prevent bleed-over
SECTION_HEADERS = [
    "Details", "Benefits", "Eligibility", "Exclusions",
    "Application Process", "Documents Required",
    "Frequently Asked Questions", "Sources And References"
]

# UI Noise to remove
NOISE_PHRASES = [
    "Check Eligibility", "Back", "Sign In",
    "Print", "Share", "News and Updates", "No new news and updates available"
]

def clean_junk(text):
    """Removes known UI noise, repeated headings, and bad characters."""
    if not text or not isinstance(text, str):
        return ""
    
    # Remove UI noise
    for noise in NOISE_PHRASES:
        text = re.sub(rf'\b{re.escape(noise)}\b', '', text, flags=re.IGNORECASE)
    
    # Remove doubled headers (e.g. "BenefitsBenefits" -> "")
    for header in SECTION_HEADERS:
        doubled = header + header
        text = re.sub(rf'{re.escape(doubled)}', '', text, flags=re.IGNORECASE)
        # Also remove exact header at the very beginning of its own section content
        text = re.sub(rf'^{re.escape(header)}\s*', '', text, flags=re.IGNORECASE)

    # Clean bad characters
    text = text.replace('\ufeff', '')
    text = text.replace('|', '')
    
    # Remove excessive spaces
    text = re.sub(r'[ \t]+', ' ', text)
    
    return text.strip()

def enforce_boundaries(text, current_section):
    """Truncates text if it bleeds into another known section."""
    if not text:
        return ""
    
    other_headers = [h for h in SECTION_HEADERS if h.lower() != current_section.lower()]
    
    # Look for a newline followed by another header
    pattern = r'\n\s*(' + '|'.join(re.escape(h) for h in other_headers) + r')\s*\n'
    
    # Search with a padded string to catch headers at the start
    match = re.search(pattern, "\n" + text + "\n", flags=re.IGNORECASE)
    if match:
        # Find exact index and truncate
        idx = text.lower().find(match.group(1).lower().strip())
        if idx != -1:
            return text[:idx].strip()
            
    return text

def convert_to_list(text):
    """Splits a block of text into a structured list based on newlines and bullet points."""
    if not text:
        return []
        
    # Split by newline first
    lines = text.split('\n')
    
    cleaned_list = []
    for line in lines:
        line = line.strip()
        if not line:
            continue
            
        # Strip bullets (e.g., "1.", "1)", "-", "•", "a.", etc.)
        # This regex matches numbers, letters, or bullet characters at the start of the string
        line = re.sub(r'^(\d+[\.\)]|[a-zA-Z][\.\)]|\*|-|•||➢|▪)\s*', '', line).strip()
        
        # Keep if it has meaningful length (e.g., more than 2 chars)
        if len(line) > 2:
            cleaned_list.append(line)
            
    # Remove duplicates while preserving order
    seen = set()
    deduped_list = []
    for item in cleaned_list:
        if item.lower() not in seen:
            seen.add(item.lower())
            deduped_list.append(item)
            
    return deduped_list

def process_scheme(raw_scheme):
    """Normalizes and cleans a single scheme dictionary."""
    
    # Ensure all keys exist according to required schema
    cleaned_scheme = {
        "scheme_name": "",
        "ministry": "",
        "description": "",
        "benefits": [],
        "eligibility": [],
        "exclusions": [],
        "application_process": [],
        "documents_required": [],
        "faqs": [],
        "sources_and_references": [],
        "url": ""
    }
    
    # 1. Process String Fields
    for field in ["scheme_name", "ministry", "description", "url"]:
        val = raw_scheme.get(field, "")
        if isinstance(val, str):
            val = clean_junk(val)
            if field == "description":
                val = enforce_boundaries(val, "Details")
            cleaned_scheme[field] = val
            
    # 2. Process List Fields
    list_mappings = {
        "benefits": "Benefits",
        "eligibility": "Eligibility",
        "exclusions": "Exclusions",
        "application_process": "Application Process",
        "documents_required": "Documents Required",
        "faqs": "Frequently Asked Questions",
        "sources_and_references": "Sources And References"
    }
    
    for field, header_name in list_mappings.items():
        val = raw_scheme.get(field, "")
        
        if isinstance(val, list):
            # If it's already a list, join it so we can run our standard pipeline
            val = "\n".join(str(v) for v in val)
            
        if isinstance(val, str):
            val = clean_junk(val)
            val = enforce_boundaries(val, header_name)
            cleaned_scheme[field] = convert_to_list(val)
            
    return cleaned_scheme

def main():
    if not INPUT_FILE.exists():
        print(f"❌ Input file not found: {INPUT_FILE}")
        return
        
    print(f"📥 Loading raw data from {INPUT_FILE}...")
    with open(INPUT_FILE, "r", encoding="utf-8") as f:
        raw_data = json.load(f)
        
    print(f"⚙️ Processing {len(raw_data)} schemes...")
    cleaned_data = []
    
    for item in raw_data:
        cleaned_item = process_scheme(item)
        
        # Optional: Only keep schemes that actually have a name
        if cleaned_item["scheme_name"]:
            cleaned_data.append(cleaned_item)
            
    print(f"📤 Saving cleaned data to {OUTPUT_FILE}...")
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(cleaned_data, f, indent=2, ensure_ascii=False)
        
    print("✅ Data Refinement Complete!")
    print(f"   Total Schemes: {len(cleaned_data)}")

if __name__ == "__main__":
    main()
