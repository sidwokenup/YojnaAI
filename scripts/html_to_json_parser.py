import json
import re
from pathlib import Path
from bs4 import BeautifulSoup

DATA_DIR = Path("data")
RAW_HTML_DIR = DATA_DIR / "raw_html"
PROCESSED_DIR = DATA_DIR / "processed"
OUTPUT_FILE = PROCESSED_DIR / "yojna_master.json"

def clean_text(text):
    if not text:
        return ""
    # Remove extra whitespace and newlines
    return re.sub(r'\s+', ' ', text).strip()

def extract_section_content(soup, section_name, possible_ids=None):
    """
    Extracts content for a specific section.
    Priority 1: Look for an element with specific ID.
    Priority 2: Look for a header with the section name.
    """
    # 1. Try finding by ID
    if possible_ids:
        if isinstance(possible_ids, str):
            possible_ids = [possible_ids]
        for pid in possible_ids:
            elem = soup.find(id=pid)
            if elem:
                # Remove the header text itself if it's inside (optional, but good for clean data)
                # Usually the header is an h3 inside the div. We can strip it or just return all text.
                # Let's return clean text of the whole div.
                return clean_text(elem.get_text())

    # 2. Fallback: Header search
    # Try to find a header (h1-h6, div) with the section name
    header = soup.find(lambda tag: tag.name in ['h2', 'h3', 'h4', 'div', 'span'] and 
                       section_name.lower() in tag.get_text().lower() and 
                       len(tag.get_text()) < 50) # Avoid matching long paragraphs
    
    if not header:
        return ""

    content = []
    curr = header.find_next_sibling()
    
    # Traverse siblings until we hit another header-like element or run out
    while curr:
        # Stop if we hit a likely next section header
        if curr.name in ['h2', 'h3'] or (curr.name == 'div' and 'font-bold' in (curr.get('class') or [])):
            break
            
        # Extract text from this element
        text = clean_text(curr.get_text())
        if text:
            content.append(text)
            
        curr = curr.find_next_sibling()
        
    return "\n".join(content)

def parse_html_file(file_path):
    with open(file_path, "r", encoding="utf-8") as f:
        html = f.read()
        
    soup = BeautifulSoup(html, "html.parser")
    
    # 1. Scheme Name
    # The first H1 is often the logo. We want the H1 with the actual title.
    # It usually has classes like "font-bold text-xl" or "text-2xl"
    scheme_name = ""
    for h1 in soup.find_all("h1"):
        text = clean_text(h1.get_text())
        if len(text) > 5: # Assume scheme name is longer than 5 chars
            scheme_name = text
            break
            
    # 2. Ministry
    # Often a subtitle or in breadcrumbs. Looking for text "Ministry of..."
    ministry = ""
    # Try finding the element containing "Ministry of"
    ministry_tag = soup.find(string=re.compile(r"Ministry of", re.IGNORECASE))
    if ministry_tag:
        ministry = clean_text(ministry_tag)
    else:
        # Fallback: look for h2/h3 above the h1
        pass # For now, keep it simple
        
    # 3. Description (Details)
    description = extract_section_content(soup, "Details", ["details"])
    
    # 4. Benefits
    benefits = extract_section_content(soup, "Benefits", ["benefits"])
    
    # 5. Eligibility
    eligibility = extract_section_content(soup, "Eligibility", ["eligibility"])
    
    # 6. Exclusions
    exclusions = extract_section_content(soup, "Exclusions", ["exclusions"])
    
    # 7. Application Process
    application_process = extract_section_content(soup, "Application Process", ["application-process", "application_process"])
    
    # 8. Documents Required
    documents_required = extract_section_content(soup, "Documents Required", ["documents-required", "documents_required"])
    
    # 9. FAQs
    faqs = extract_section_content(soup, "Frequently Asked Questions", ["faq", "faqs"])
    
    # 10. Sources
    sources = extract_section_content(soup, "Sources And References", ["sources", "sources-and-references"])
    
    return {
        "scheme_name": scheme_name,
        "ministry": ministry,
        "description": description,
        "benefits": benefits,
        "eligibility": eligibility,
        "exclusions": exclusions,
        "application_process": application_process,
        "documents_required": documents_required,
        "faqs": faqs,
        "sources_and_references": sources,
        "slug": file_path.stem,
        "url": f"https://www.myscheme.gov.in/schemes/{file_path.stem}"
    }

def main():
    if not RAW_HTML_DIR.exists():
        print(f"❌ Raw HTML directory not found: {RAW_HTML_DIR}")
        return

    schemes = []
    files = list(RAW_HTML_DIR.glob("*.html"))
    print(f"🔍 Found {len(files)} HTML files to parse...")
    
    for file in files:
        try:
            data = parse_html_file(file)
            if data["scheme_name"]: # Only add if we at least found a name
                schemes.append(data)
        except Exception as e:
            print(f"⚠️ Error parsing {file.name}: {e}")
            
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(schemes, f, indent=2, ensure_ascii=False)
        
    print(f"✅ Successfully parsed {len(schemes)} schemes.")
    print(f"📂 Output saved to: {OUTPUT_FILE}")

if __name__ == "__main__":
    main()
