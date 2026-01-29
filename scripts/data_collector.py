"""
YOJNA AI - Data Collection Script
==================================
Automated data collector for government scheme datasets from data.gov.in

Usage:
    python data_collector.py --mode search --query "scholarship"
    python data_collector.py --mode download --url "dataset_url"
    python data_collector.py --mode batch --inventory data_sources_inventory.json
"""

import requests
import json
import os
import time
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Optional
import argparse


class DataCollector:
    """Automated data collection from data.gov.in and other government sources"""
    
    def __init__(self, output_dir: str = "data/raw"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        
    def search_data_gov_in(self, query: str, page: int = 1) -> Dict:
        """
        Search data.gov.in for datasets
        
        Args:
            query: Search term (e.g., "scholarship", "startup", "msme")
            page: Page number for results
            
        Returns:
            Dictionary with search results
        """
        print(f"🔍 Searching data.gov.in for: {query}")
        
        # Note: data.gov.in may require manual browsing
        # This is a template - adjust based on actual API/website structure
        search_url = f"https://data.gov.in/search/site?query={query}&page={page}"
        
        try:
            response = self.session.get(search_url, timeout=30)
            response.raise_for_status()
            
            print(f"✅ Search successful. Status: {response.status_code}")
            print(f"📄 Please visit: {search_url}")
            print(f"   Browse datasets and note down download URLs manually.")
            
            return {
                "query": query,
                "search_url": search_url,
                "status": "manual_browse_required",
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            print(f"❌ Search failed: {str(e)}")
            return {"error": str(e)}
    
    def download_dataset(self, url: str, filename: Optional[str] = None) -> bool:
        """
        Download a dataset from given URL
        
        Args:
            url: Direct download URL
            filename: Optional custom filename
            
        Returns:
            True if successful, False otherwise
        """
        print(f"⬇️  Downloading from: {url}")
        
        try:
            response = self.session.get(url, timeout=60, stream=True)
            response.raise_for_status()
            
            # Determine filename
            if not filename:
                filename = url.split('/')[-1]
                if '?' in filename:
                    filename = filename.split('?')[0]
                if not filename.endswith(('.json', '.csv', '.xlsx')):
                    filename += '.json'
            
            filepath = self.output_dir / filename
            
            # Download with progress
            total_size = int(response.headers.get('content-length', 0))
            
            with open(filepath, 'wb') as f:
                if total_size == 0:
                    f.write(response.content)
                else:
                    downloaded = 0
                    for chunk in response.iter_content(chunk_size=8192):
                        if chunk:
                            f.write(chunk)
                            downloaded += len(chunk)
                            progress = (downloaded / total_size) * 100
                            print(f"   Progress: {progress:.1f}%", end='\r')
            
            print(f"\n✅ Downloaded: {filepath}")
            print(f"   Size: {os.path.getsize(filepath)} bytes")
            
            return True
            
        except Exception as e:
            print(f"❌ Download failed: {str(e)}")
            return False
    
    def download_from_inventory(self, inventory_path: str, status_filter: str = "pending"):
        """
        Download all datasets from inventory file
        
        Args:
            inventory_path: Path to data_sources_inventory.json
            status_filter: Only download datasets with this status
        """
        print(f"📋 Loading inventory: {inventory_path}")
        
        try:
            with open(inventory_path, 'r') as f:
                inventory = json.load(f)
            
            all_sources = []
            for domain in ['student_schemes', 'startup_schemes', 'msme_schemes']:
                if domain in inventory['data_sources']:
                    all_sources.extend(inventory['data_sources'][domain])
            
            pending_sources = [s for s in all_sources if s.get('status') == status_filter]
            
            print(f"📊 Found {len(pending_sources)} {status_filter} sources to process")
            
            for idx, source in enumerate(pending_sources, 1):
                print(f"\n{'='*60}")
                print(f"[{idx}/{len(pending_sources)}] Processing: {source['name']}")
                print(f"Domain: {source['domain']} | Category: {source['category']}")
                print(f"URL: {source['url']}")
                print(f"{'='*60}")
                
                # For data.gov.in, we need manual browsing
                if 'data.gov.in' in source['url']:
                    result = self.search_data_gov_in(source['url'].split('=')[-1])
                    print(f"\n⚠️  MANUAL ACTION REQUIRED:")
                    print(f"   1. Visit: {result.get('search_url', source['url'])}")
                    print(f"   2. Find relevant datasets")
                    print(f"   3. Copy download URLs")
                    print(f"   4. Run: python data_collector.py --mode download --url <dataset_url>")
                    
                    # Save search info
                    search_log_file = self.output_dir / f"search_log_{source['id']}.json"
                    with open(search_log_file, 'w') as f:
                        json.dump(result, f, indent=2)
                
                time.sleep(2)  # Be respectful to servers
            
        except Exception as e:
            print(f"❌ Inventory processing failed: {str(e)}")
    
    def create_manual_entry_template(self, domain: str):
        """
        Create a JSON template for manual data entry
        
        Args:
            domain: student, startup, or msme
        """
        template = {
            "metadata": {
                "domain": domain,
                "collection_date": datetime.now().isoformat(),
                "source": "manual_entry",
                "total_schemes": 0
            },
            "schemes": [
                {
                    "scheme_id": "unique_id",
                    "scheme_name": "Full Scheme Name",
                    "ministry": "Ministry Name",
                    "category": "Category",
                    "description": "Brief description",
                    "eligibility": {
                        "age": "",
                        "income": "",
                        "education": "",
                        "other_criteria": []
                    },
                    "benefits": {
                        "amount": "",
                        "type": "grant/loan/subsidy/scholarship",
                        "duration": ""
                    },
                    "documents_required": [],
                    "application_process": {
                        "online_url": "",
                        "offline_process": "",
                        "deadline": ""
                    },
                    "state": "Central/State Name",
                    "official_link": "",
                    "last_updated": ""
                }
            ]
        }
        
        template_file = self.output_dir / f"{domain}_manual_template.json"
        with open(template_file, 'w') as f:
            json.dump(template, f, indent=2)
        
        print(f"✅ Template created: {template_file}")
        print(f"   Fill this template with scheme data manually")


def main():
    parser = argparse.ArgumentParser(description='YOJNA AI Data Collector')
    parser.add_argument('--mode', choices=['search', 'download', 'batch', 'template'], 
                       required=True, help='Operation mode')
    parser.add_argument('--query', help='Search query for data.gov.in')
    parser.add_argument('--url', help='Direct download URL')
    parser.add_argument('--inventory', default='data_sources_inventory.json',
                       help='Path to inventory file')
    parser.add_argument('--domain', choices=['student', 'startup', 'msme'],
                       help='Domain for template creation')
    parser.add_argument('--output', default='data/raw', help='Output directory')
    
    args = parser.parse_args()
    
    collector = DataCollector(output_dir=args.output)
    
    if args.mode == 'search':
        if not args.query:
            print("❌ --query required for search mode")
            return
        collector.search_data_gov_in(args.query)
    
    elif args.mode == 'download':
        if not args.url:
            print("❌ --url required for download mode")
            return
        collector.download_dataset(args.url)
    
    elif args.mode == 'batch':
        collector.download_from_inventory(args.inventory)
    
    elif args.mode == 'template':
        if not args.domain:
            print("❌ --domain required for template mode")
            return
        collector.create_manual_entry_template(args.domain)


if __name__ == "__main__":
    print("""
    ╔═══════════════════════════════════════════════════════════╗
    ║           YOJNA AI - Data Collection Tool                 ║
    ║                                                           ║
    ║  Collecting Government Scheme Data for AI Processing     ║
    ╚═══════════════════════════════════════════════════════════╝
    """)
    main()
