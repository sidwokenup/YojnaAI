"""
YOJNA AI - Manual JSON Data Formatter
======================================
When data.gov.in shows JSON in browser but download doesn't work,
use this script to format and save the copied JSON properly.

Usage:
    1. Copy JSON content from browser
    2. Paste into a file: raw_data.json
    3. Run: python format_copied_json.py raw_data.json output_name.json
"""

import json
import sys
from pathlib import Path
from datetime import datetime


def format_datagov_json(input_file: str, output_file: str, domain: str = "student"):
    """
    Format raw JSON from data.gov.in browser view into our scheme format
    
    Args:
        input_file: File with copied JSON
        output_file: Where to save formatted data
        domain: student/startup/msme
    """
    
    print(f"📋 Reading: {input_file}")
    
    try:
        # Read the raw JSON
        with open(input_file, 'r', encoding='utf-8') as f:
            raw_data = json.load(f)
        
        print(f"   ✅ Valid JSON loaded")
        print(f"   Keys found: {list(raw_data.keys())}")
        
        # Create our formatted structure
        formatted = {
            "metadata": {
                "domain": domain,
                "collection_date": datetime.now().isoformat(),
                "source": "data.gov.in (manual copy from browser)",
                "original_format": "browser_json",
                "raw_data_keys": list(raw_data.keys())
            },
            "raw_data": raw_data,
            "schemes": [],
            "notes": "Data manually copied from data.gov.in browser view"
        }
        
        # Try to extract meaningful data
        if 'data' in raw_data and isinstance(raw_data['data'], list):
            formatted["metadata"]["total_records"] = len(raw_data['data'])
            print(f"   📊 Found {len(raw_data['data'])} data records")
        
        if 'fields' in raw_data:
            formatted["metadata"]["fields"] = raw_data['fields']
            print(f"   📋 Found {len(raw_data['fields'])} field definitions")
        
        # Save formatted data
        output_path = Path(output_file)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(formatted, f, indent=2, ensure_ascii=False)
        
        file_size = output_path.stat().st_size / 1024
        print(f"\n   💾 Saved: {output_path}")
        print(f"   Size: {file_size:.1f} KB")
        print(f"   ✅ Ready to use in YOJNA AI!")
        
        return True
        
    except json.JSONDecodeError as e:
        print(f"   ❌ Invalid JSON: {str(e)}")
        print(f"\n   💡 TIP: Make sure you copied the ENTIRE JSON")
        print(f"      Should start with {{ and end with }}")
        return False
    
    except Exception as e:
        print(f"   ❌ Error: {str(e)}")
        return False


def quick_save_from_clipboard():
    """
    Interactive mode - paste JSON directly
    """
    print("\n" + "="*60)
    print("QUICK SAVE MODE")
    print("="*60)
    print("\nPaste your JSON content below.")
    print("Press Ctrl+D (Linux/Mac) or Ctrl+Z then Enter (Windows) when done:\n")
    
    lines = []
    try:
        while True:
            line = input()
            lines.append(line)
    except EOFError:
        pass
    
    json_text = '\n'.join(lines)
    
    if not json_text.strip():
        print("\n❌ No data pasted!")
        return
    
    # Try to parse
    try:
        data = json.loads(json_text)
        
        # Ask for filename
        print("\n✅ Valid JSON!")
        print(f"\nEnter filename (e.g., student_vidyasiri_20260129.json):")
        filename = input().strip()
        
        if not filename:
            filename = f"dataset_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        if not filename.endswith('.json'):
            filename += '.json'
        
        # Ask for domain
        print("\nDomain? (student/startup/msme) [student]:")
        domain = input().strip() or "student"
        
        # Save it
        formatted = {
            "metadata": {
                "domain": domain,
                "collection_date": datetime.now().isoformat(),
                "source": "data.gov.in (manual paste)",
                "method": "copy_paste_from_browser"
            },
            "raw_data": data
        }
        
        output_path = Path("../data/raw") / filename
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(formatted, f, indent=2, ensure_ascii=False)
        
        print(f"\n💾 Saved: {output_path}")
        print(f"✅ Done!")
        
    except json.JSONDecodeError as e:
        print(f"\n❌ Invalid JSON: {str(e)}")


if __name__ == "__main__":
    print("""
    ╔═══════════════════════════════════════════════════════════╗
    ║     YOJNA AI - Manual JSON Formatter                      ║
    ║                                                           ║
    ║  For when data.gov.in won't download but shows JSON      ║
    ╚═══════════════════════════════════════════════════════════╝
    """)
    
    if len(sys.argv) == 1:
        # No arguments - interactive mode
        quick_save_from_clipboard()
    
    elif len(sys.argv) >= 3:
        # File mode
        input_file = sys.argv[1]
        output_file = sys.argv[2]
        domain = sys.argv[3] if len(sys.argv) > 3 else "student"
        
        format_datagov_json(input_file, output_file, domain)
    
    else:
        print("\nUsage:")
        print("  Interactive: python format_copied_json.py")
        print("  File mode:   python format_copied_json.py input.json output.json [domain]")
