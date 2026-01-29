"""
YOJNA AI - Data Validation Script
===================================
Validates downloaded datasets for completeness, format, and quality

Usage:
    python validate_downloads.py
    python validate_downloads.py --directory data/raw
    python validate_downloads.py --report
"""

import json
import os
from pathlib import Path
from datetime import datetime
from typing import Dict, List
import argparse


class DataValidator:
    """Validates collected government scheme datasets"""
    
    def __init__(self, data_dir: str = "data/raw"):
        self.data_dir = Path(data_dir)
        self.validation_results = {
            "total_files": 0,
            "valid_files": 0,
            "invalid_files": 0,
            "total_schemes": 0,
            "issues": [],
            "summary_by_domain": {
                "student": {"files": 0, "schemes": 0},
                "startup": {"files": 0, "schemes": 0},
                "msme": {"files": 0, "schemes": 0}
            }
        }
    
    def validate_json_format(self, filepath: Path) -> tuple[bool, str]:
        """
        Validate if file is valid JSON
        
        Returns:
            (is_valid, error_message)
        """
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
            return True, "Valid JSON"
        except json.JSONDecodeError as e:
            return False, f"Invalid JSON: {str(e)}"
        except UnicodeDecodeError:
            return False, "Encoding error - not UTF-8"
        except Exception as e:
            return False, f"Error: {str(e)}"
    
    def validate_naming_convention(self, filename: str) -> tuple[bool, str]:
        """
        Validate if filename follows naming convention
        Expected: domain_category_source_date.json
        
        Returns:
            (is_valid, message)
        """
        if not filename.endswith('.json'):
            return False, "Not a JSON file"
        
        parts = filename.replace('.json', '').split('_')
        
        if len(parts) < 3:
            return False, "Naming convention not followed (domain_category_source_date.json)"
        
        domain = parts[0]
        if domain not in ['student', 'startup', 'msme']:
            return False, f"Invalid domain '{domain}'. Must be: student, startup, or msme"
        
        return True, f"Domain: {domain}"
    
    def count_schemes(self, filepath: Path) -> int:
        """
        Count number of schemes in dataset
        Handles different JSON structures
        """
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Try common structures
            if isinstance(data, list):
                return len(data)
            elif isinstance(data, dict):
                if 'schemes' in data:
                    return len(data['schemes'])
                elif 'data' in data:
                    return len(data['data'])
                elif 'records' in data:
                    return len(data['records'])
                else:
                    # Count top-level items that look like schemes
                    return len([k for k in data.keys() if not k.startswith('_')])
            
            return 0
            
        except Exception:
            return 0
    
    def check_required_fields(self, filepath: Path) -> tuple[bool, List[str]]:
        """
        Check if dataset has essential fields for scheme data
        
        Returns:
            (has_required_fields, missing_fields)
        """
        required_fields = ['name', 'eligibility', 'benefits']
        alternative_fields = {
            'name': ['scheme_name', 'title', 'schemeName'],
            'eligibility': ['eligible', 'eligibility_criteria', 'criteria'],
            'benefits': ['benefit', 'amount', 'financial_assistance']
        }
        
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Get first record to check fields
            first_record = None
            if isinstance(data, list) and len(data) > 0:
                first_record = data[0]
            elif isinstance(data, dict):
                if 'schemes' in data and len(data['schemes']) > 0:
                    first_record = data['schemes'][0]
                elif 'data' in data and len(data['data']) > 0:
                    first_record = data['data'][0]
            
            if not first_record or not isinstance(first_record, dict):
                return False, ["Cannot determine structure"]
            
            # Check for required or alternative fields
            missing = []
            for field in required_fields:
                has_field = field in first_record
                if not has_field:
                    # Check alternatives
                    has_alternative = any(alt in first_record for alt in alternative_fields.get(field, []))
                    if not has_alternative:
                        missing.append(field)
            
            return len(missing) == 0, missing
            
        except Exception as e:
            return False, [f"Error: {str(e)}"]
    
    def validate_file(self, filepath: Path) -> Dict:
        """
        Perform comprehensive validation on a single file
        
        Returns:
            Dictionary with validation results
        """
        result = {
            "filename": filepath.name,
            "filepath": str(filepath),
            "is_valid": True,
            "issues": [],
            "warnings": [],
            "scheme_count": 0,
            "domain": "unknown"
        }
        
        # Check JSON format
        is_json_valid, json_msg = self.validate_json_format(filepath)
        if not is_json_valid:
            result["is_valid"] = False
            result["issues"].append(f"JSON Format: {json_msg}")
            return result
        
        # Check naming convention
        is_naming_valid, naming_msg = self.validate_naming_convention(filepath.name)
        if not is_naming_valid:
            result["warnings"].append(f"Naming: {naming_msg}")
        else:
            result["domain"] = naming_msg.split(": ")[1]
        
        # Count schemes
        scheme_count = self.count_schemes(filepath)
        result["scheme_count"] = scheme_count
        
        if scheme_count == 0:
            result["warnings"].append("No schemes found or empty dataset")
        
        # Check required fields
        has_fields, missing = self.check_required_fields(filepath)
        if not has_fields:
            result["warnings"].append(f"Missing fields: {', '.join(missing)}")
        
        return result
    
    def validate_all(self) -> Dict:
        """
        Validate all files in the data directory
        
        Returns:
            Complete validation report
        """
        if not self.data_dir.exists():
            return {
                "error": f"Directory not found: {self.data_dir}",
                "status": "failed"
            }
        
        json_files = list(self.data_dir.glob("*.json"))
        
        if not json_files:
            return {
                "error": "No JSON files found in directory",
                "status": "no_data",
                "directory": str(self.data_dir)
            }
        
        self.validation_results["total_files"] = len(json_files)
        
        print(f"\n🔍 Validating {len(json_files)} files in {self.data_dir}...\n")
        
        for idx, filepath in enumerate(json_files, 1):
            print(f"[{idx}/{len(json_files)}] Validating: {filepath.name}... ", end="")
            
            result = self.validate_file(filepath)
            
            if result["is_valid"]:
                self.validation_results["valid_files"] += 1
                self.validation_results["total_schemes"] += result["scheme_count"]
                
                # Update domain summary
                domain = result["domain"]
                if domain in self.validation_results["summary_by_domain"]:
                    self.validation_results["summary_by_domain"][domain]["files"] += 1
                    self.validation_results["summary_by_domain"][domain]["schemes"] += result["scheme_count"]
                
                if result["warnings"]:
                    print(f"⚠️  Valid (with warnings)")
                    for warning in result["warnings"]:
                        print(f"      ⚠️  {warning}")
                else:
                    print(f"✅ Valid ({result['scheme_count']} schemes)")
            else:
                self.validation_results["invalid_files"] += 1
                print(f"❌ Invalid")
                for issue in result["issues"]:
                    print(f"      ❌ {issue}")
            
            self.validation_results["issues"].append(result)
        
        return self.validation_results
    
    def generate_report(self) -> str:
        """Generate formatted validation report"""
        
        report = f"""
╔═══════════════════════════════════════════════════════════╗
║         YOJNA AI - Data Validation Report                 ║
║                                                           ║
║  Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}                       ║
╚═══════════════════════════════════════════════════════════╝

📊 SUMMARY
{'='*60}
Total Files Found       : {self.validation_results['total_files']}
Valid Files            : {self.validation_results['valid_files']} ✅
Invalid Files          : {self.validation_results['invalid_files']} ❌
Total Schemes Collected: {self.validation_results['total_schemes']}

📂 BY DOMAIN
{'='*60}
"""
        
        for domain, stats in self.validation_results['summary_by_domain'].items():
            report += f"{domain.upper():.<20} : {stats['files']} files, {stats['schemes']} schemes\n"
        
        report += f"\n🎯 COLLECTION PROGRESS\n{'='*60}\n"
        
        total_target = 100
        current = self.validation_results['total_schemes']
        progress = min(100, (current / total_target) * 100)
        
        bar_length = 40
        filled = int(bar_length * progress / 100)
        bar = '█' * filled + '░' * (bar_length - filled)
        
        report += f"Target: {total_target} schemes\n"
        report += f"Current: {current} schemes\n"
        report += f"Progress: [{bar}] {progress:.1f}%\n"
        
        if current < total_target:
            remaining = total_target - current
            report += f"\n⚠️  Still need {remaining} more schemes to reach target!\n"
        else:
            report += f"\n🎉 Target achieved! Excellent work!\n"
        
        report += f"\n💡 RECOMMENDATIONS\n{'='*60}\n"
        
        if self.validation_results['invalid_files'] > 0:
            report += "⚠️  Fix invalid files before proceeding to normalization\n"
        
        domain_status = {
            'student': self.validation_results['summary_by_domain']['student']['schemes'],
            'startup': self.validation_results['summary_by_domain']['startup']['schemes'],
            'msme': self.validation_results['summary_by_domain']['msme']['schemes']
        }
        
        for domain, count in domain_status.items():
            if count < 30:
                report += f"⚠️  {domain.capitalize()} domain needs more data ({count}/30 schemes)\n"
        
        if self.validation_results['total_schemes'] >= total_target:
            report += "\n✅ Data collection complete! Ready for normalization pipeline.\n"
        
        report += f"\n{'='*60}\n"
        
        return report
    
    def save_report(self, output_file: str = "data/validation_report.txt"):
        """Save validation report to file"""
        report = self.generate_report()
        
        output_path = Path(output_file)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(report)
        
        print(f"\n📄 Report saved to: {output_path}")


def main():
    parser = argparse.ArgumentParser(description='YOJNA AI Data Validator')
    parser.add_argument('--directory', default='data/raw', 
                       help='Directory containing datasets')
    parser.add_argument('--report', action='store_true',
                       help='Generate and save detailed report')
    
    args = parser.parse_args()
    
    validator = DataValidator(data_dir=args.directory)
    results = validator.validate_all()
    
    if 'error' in results:
        print(f"\n❌ Error: {results['error']}")
        if results['status'] == 'no_data':
            print("\n💡 No data found. Start collecting data using:")
            print("   python scripts/data_collector.py --mode search --query 'scholarship'")
        return
    
    # Print report
    print(validator.generate_report())
    
    if args.report:
        validator.save_report()


if __name__ == "__main__":
    main()
