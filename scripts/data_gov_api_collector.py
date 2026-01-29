"""
YOJNA AI - data.gov.in API-based Data Collector
================================================
Uses official data.gov.in APIs to download datasets automatically

Usage:
    python data_gov_api_collector.py --resource-id "RESOURCE_ID"
    python data_gov_api_collector.py --search "scholarship"
    python data_gov_api_collector.py --batch datasets_to_download.txt
"""

import requests
import json
import time
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional
import argparse


class DataGovAPICollector:
    """
    Official API-based collector for data.gov.in
    
    HOW TO GET RESOURCE ID:
    1. Go to data.gov.in
    2. Find a dataset (e.g., "PostMatric Scholarship")
    3. Click on it
    4. Look at URL or click "Request API" button
    5. Resource ID is shown in the API endpoint
    
    Example: https://data.gov.in/api/datastore/resource.json?resource_id=YOUR_RESOURCE_ID
    """
    
    def __init__(self, output_dir: str = "../data/raw", api_key: Optional[str] = None):
        self.base_url = "https://data.gov.in/api/datastore/resource.json"
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.api_key = api_key  # Optional - some APIs work without key
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
    
    def fetch_dataset(self, resource_id: str, limit: int = 10000) -> Optional[Dict]:
        """
        Fetch dataset from data.gov.in using resource ID
        
        Args:
            resource_id: The resource ID from data.gov.in
            limit: Maximum records to fetch (default 10000)
            
        Returns:
            Dictionary with dataset or None if failed
        """
        print(f"🔍 Fetching dataset: {resource_id}")
        
        params = {
            'resource_id': resource_id,
            'limit': limit
        }
        
        # Add API key if available
        if self.api_key:
            params['api-key'] = self.api_key
        
        try:
            response = self.session.get(
                self.base_url,
                params=params,
                timeout=60
            )
            
            print(f"   Status Code: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                
                # Check if data is valid
                if 'records' in data:
                    record_count = len(data['records'])
                    print(f"   ✅ Success! Found {record_count} records")
                    return data
                else:
                    print(f"   ⚠️  Warning: No 'records' field in response")
                    print(f"   Response keys: {list(data.keys())}")
                    return data
            
            elif response.status_code == 401:
                print(f"   ❌ Unauthorized - API key may be required")
                print(f"   Visit: https://data.gov.in/ogpl/apis")
                print(f"   Register and get API key, then use --api-key parameter")
                return None
            
            else:
                print(f"   ❌ Failed with status: {response.status_code}")
                print(f"   Response: {response.text[:200]}")
                return None
                
        except requests.exceptions.Timeout:
            print(f"   ❌ Request timeout - dataset may be too large")
            print(f"   Try reducing --limit parameter")
            return None
        
        except Exception as e:
            print(f"   ❌ Error: {str(e)}")
            return None
    
    def save_dataset(self, data: Dict, resource_id: str, custom_name: Optional[str] = None) -> bool:
        """
        Save dataset to JSON file
        
        Args:
            data: Dataset dictionary
            resource_id: Resource ID (for filename)
            custom_name: Optional custom filename
            
        Returns:
            True if saved successfully
        """
        if custom_name:
            filename = custom_name
        else:
            # Auto-generate filename
            date_str = datetime.now().strftime('%Y%m%d')
            filename = f"dataset_{resource_id}_{date_str}.json"
        
        filepath = self.output_dir / filename
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            
            file_size = filepath.stat().st_size / 1024  # KB
            print(f"   💾 Saved: {filepath}")
            print(f"   Size: {file_size:.1f} KB")
            
            return True
            
        except Exception as e:
            print(f"   ❌ Save failed: {str(e)}")
            return False
    
    def extract_scheme_info(self, data: Dict, domain: str = "student") -> Dict:
        """
        Convert raw API data to our scheme format
        
        Args:
            data: Raw data from API
            domain: student, startup, or msme
            
        Returns:
            Formatted scheme data
        """
        formatted = {
            "metadata": {
                "domain": domain,
                "collection_date": datetime.now().isoformat(),
                "source": "data.gov.in API",
                "raw_data_keys": list(data.keys()) if isinstance(data, dict) else [],
                "total_records": len(data.get('records', [])) if isinstance(data, dict) else 0
            },
            "raw_data": data,
            "schemes": []
        }
        
        # Try to extract schemes from records
        if isinstance(data, dict) and 'records' in data:
            records = data['records']
            
            # Check if records look like schemes
            if records and isinstance(records, list):
                formatted["schemes"] = records
                print(f"   📊 Extracted {len(records)} records as schemes")
        
        return formatted
    
    def download_from_list(self, list_file: str):
        """
        Download multiple datasets from a list file
        
        File format (one per line):
        resource_id,custom_name,domain
        
        Example:
        abc123,student_postmatric,student
        xyz789,startup_sisfs,startup
        """
        print(f"📋 Loading dataset list from: {list_file}")
        
        try:
            with open(list_file, 'r') as f:
                lines = f.readlines()
            
            datasets = []
            for line in lines:
                line = line.strip()
                if line and not line.startswith('#'):
                    parts = line.split(',')
                    if len(parts) >= 1:
                        datasets.append({
                            'resource_id': parts[0].strip(),
                            'custom_name': parts[1].strip() if len(parts) > 1 else None,
                            'domain': parts[2].strip() if len(parts) > 2 else 'student'
                        })
            
            print(f"   Found {len(datasets)} datasets to download\n")
            
            for idx, dataset in enumerate(datasets, 1):
                print(f"{'='*60}")
                print(f"[{idx}/{len(datasets)}] Downloading: {dataset['resource_id']}")
                print(f"{'='*60}")
                
                # Fetch data
                data = self.fetch_dataset(dataset['resource_id'])
                
                if data:
                    # Format it
                    formatted = self.extract_scheme_info(data, dataset['domain'])
                    
                    # Save it
                    filename = dataset['custom_name'] or f"dataset_{dataset['resource_id']}.json"
                    if not filename.endswith('.json'):
                        filename += '.json'
                    
                    self.save_dataset(formatted, dataset['resource_id'], filename)
                
                # Be respectful to the API
                time.sleep(2)
                print()
            
            print(f"✅ Batch download complete!")
            
        except FileNotFoundError:
            print(f"❌ File not found: {list_file}")
        except Exception as e:
            print(f"❌ Error: {str(e)}")


def create_sample_batch_file():
    """Create a sample batch download file"""
    sample = """# data.gov.in Resource IDs to Download
# Format: resource_id,custom_filename,domain
# Lines starting with # are ignored

# STUDENT SCHEMES (Find resource IDs from data.gov.in)
# Example format (replace with actual resource IDs):
# 9ef84268-d588-465a-a308-a864a43d0070,student_postmatric_sc,student
# abc123-def456-ghi789,student_vidyasiri,student

# STARTUP SCHEMES
# xyz789-abc123,startup_sisfs,startup

# MSME SCHEMES  
# def456-ghi789,msme_pmegp,msme

# HOW TO FIND RESOURCE ID:
# 1. Go to https://data.gov.in
# 2. Search for dataset (e.g., "Post Matric Scholarship")
# 3. Click on dataset
# 4. Click "Request API" button or check URL
# 5. Copy the resource_id parameter
# 6. Add it to this file with custom name and domain
"""
    
    with open('datasets_to_download.txt', 'w') as f:
        f.write(sample)
    
    print("✅ Created sample file: datasets_to_download.txt")
    print("   Edit this file with actual resource IDs from data.gov.in")


def main():
    parser = argparse.ArgumentParser(
        description='data.gov.in API-based Dataset Collector',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Download single dataset
  python data_gov_api_collector.py --resource-id "9ef84268-d588-465a-a308-a864a43d0070"
  
  # Download with custom name
  python data_gov_api_collector.py --resource-id "abc123" --name "student_postmatric.json"
  
  # Download multiple datasets from list
  python data_gov_api_collector.py --batch datasets_to_download.txt
  
  # Create sample batch file
  python data_gov_api_collector.py --create-sample
  
  # Use API key (if required)
  python data_gov_api_collector.py --resource-id "abc123" --api-key "YOUR_API_KEY"
        """
    )
    
    parser.add_argument('--resource-id', help='Resource ID from data.gov.in')
    parser.add_argument('--name', help='Custom filename for output')
    parser.add_argument('--domain', choices=['student', 'startup', 'msme'], 
                       default='student', help='Scheme domain')
    parser.add_argument('--batch', help='Batch download from file')
    parser.add_argument('--api-key', help='API key from data.gov.in')
    parser.add_argument('--limit', type=int, default=10000, 
                       help='Max records to fetch')
    parser.add_argument('--output', default='../data/raw', 
                       help='Output directory')
    parser.add_argument('--create-sample', action='store_true',
                       help='Create sample batch file')
    
    args = parser.parse_args()
    
    if args.create_sample:
        create_sample_batch_file()
        return
    
    collector = DataGovAPICollector(
        output_dir=args.output,
        api_key=args.api_key
    )
    
    if args.resource_id:
        # Single dataset download
        data = collector.fetch_dataset(args.resource_id, args.limit)
        
        if data:
            formatted = collector.extract_scheme_info(data, args.domain)
            collector.save_dataset(formatted, args.resource_id, args.name)
    
    elif args.batch:
        # Batch download
        collector.download_from_list(args.batch)
    
    else:
        print("❌ Please provide --resource-id or --batch")
        print("   Use --help for usage examples")


if __name__ == "__main__":
    print("""
    ╔═══════════════════════════════════════════════════════════╗
    ║     YOJNA AI - data.gov.in API Collector                  ║
    ║                                                           ║
    ║  Official API-based data collection (No scraping!)       ║
    ╚═══════════════════════════════════════════════════════════╝
    """)
    main()
