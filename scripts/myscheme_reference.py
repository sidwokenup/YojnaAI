"""
YOJNA AI - MyScheme Reference Scraper
======================================
Helper tool to browse MyScheme portal and document scheme names for further research

NOTE: This is a REFERENCE tool only. It helps you identify scheme names,
which you then manually verify and document from official sources.

Usage:
    python myscheme_reference.py --category education
    python myscheme_reference.py --category startup
    python myscheme_reference.py --category msme
"""

import requests
from bs4 import BeautifulSoup
import json
import time
from typing import List, Dict
import argparse


class MySchemeReference:
    """Reference tool to identify schemes from MyScheme portal"""
    
    def __init__(self):
        self.base_url = "https://www.myscheme.gov.in"
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
    
    def get_scheme_categories(self) -> Dict:
        """
        Get available scheme categories from MyScheme
        
        This is a template - actual implementation depends on MyScheme structure
        """
        print("🔍 Browsing MyScheme portal...")
        print(f"   URL: {self.base_url}")
        print()
        print("⚠️  MANUAL BROWSING REQUIRED")
        print("="*60)
        print()
        print("Please follow these steps:")
        print()
        print("1. Open browser and visit: https://www.myscheme.gov.in")
        print("2. Browse schemes by category:")
        print("   - Education & Learning")
        print("   - Business & Entrepreneurship")  
        print("   - Banking & Finance")
        print("3. Note down scheme names you find")
        print("4. For each scheme:")
        print("   - Note the full scheme name")
        print("   - Note the ministry/department")
        print("   - Note any eligibility hints")
        print("   - Copy the official link if available")
        print()
        print("5. Then search for these schemes on:")
        print("   - data.gov.in (for datasets)")
        print("   - Ministry websites (for official details)")
        print("   - Google: 'scheme_name official guidelines PDF'")
        print()
        print("6. Use the manual template to document:")
        print("   python scripts/data_collector.py --mode template --domain student")
        print()
        
        return {
            "status": "manual_browse_required",
            "url": self.base_url,
            "categories": {
                "student": "Education & Learning",
                "startup": "Business & Entrepreneurship", 
                "msme": "Banking & Finance"
            }
        }
    
    def create_scheme_checklist(self, domain: str) -> Dict:
        """
        Create a checklist of common schemes to look for
        """
        checklists = {
            "student": {
                "title": "Student Schemes to Find",
                "schemes": [
                    "Post Matric Scholarship for SC Students",
                    "Post Matric Scholarship for ST Students",
                    "Post Matric Scholarship for OBC Students",
                    "Post Matric Scholarship for Minorities",
                    "Pre Matric Scholarship for SC/ST",
                    "National Means cum Merit Scholarship",
                    "Central Sector Scheme of Scholarship",
                    "INSPIRE Scholarship (SHE)",
                    "Prime Minister's Scholarship Scheme",
                    "Ishan Uday Special Scholarship",
                    "Begum Hazrat Mahal National Scholarship",
                    "State Scholarships (Karnataka, Maharashtra, etc.)",
                    "Merit Scholarships for Professional Courses",
                    "Girl Child Education Schemes",
                    "Minority Scholarships"
                ]
            },
            "startup": {
                "title": "Startup Schemes to Find",
                "schemes": [
                    "Startup India Seed Fund Scheme (SISFS)",
                    "Fund of Funds for Startups (FFS)",
                    "Atal Innovation Mission (AIM)",
                    "Atal Incubation Centres (AIC)",
                    "NIDHI Programme",
                    "Technology Development Board",
                    "Credit Guarantee Scheme for Startups",
                    "SAMRIDH Programme",
                    "State Startup Policies",
                    "Karnataka Startup Policy",
                    "Maharashtra Startup Week",
                    "Tamil Nadu Startup Policy",
                    "Startup India Hub Support",
                    "Patent Application Support",
                    "Incubation Support Schemes"
                ]
            },
            "msme": {
                "title": "MSME Schemes to Find",
                "schemes": [
                    "PMEGP (Prime Minister's Employment Generation Programme)",
                    "CGTMSE (Credit Guarantee Trust for Micro & Small Enterprises)",
                    "MUDRA Loan Scheme",
                    "Stand-Up India Scheme",
                    "ECLGS (Emergency Credit Line Guarantee Scheme)",
                    "CLCSS (Credit Linked Capital Subsidy Scheme)",
                    "Technology Upgradation Fund",
                    "Cluster Development Programme",
                    "Marketing Assistance Scheme",
                    "ISO Certification Reimbursement",
                    "ZED Certification",
                    "Market Development Assistance",
                    "Trade Fair Participation Support",
                    "MSME Export Promotion",
                    "State MSME Policies"
                ]
            }
        }
        
        return checklists.get(domain, {})
    
    def generate_research_plan(self, domain: str) -> str:
        """
        Generate a research plan for collecting data
        """
        checklist = self.create_scheme_checklist(domain)
        
        plan = f"""
╔═══════════════════════════════════════════════════════════╗
║     {checklist.get('title', 'Schemes').center(55)}     ║
╚═══════════════════════════════════════════════════════════╝

RESEARCH PLAN FOR {domain.upper()} DOMAIN
{'='*60}

SCHEMES TO RESEARCH:
"""
        
        for idx, scheme in enumerate(checklist.get('schemes', []), 1):
            plan += f"\n{idx:2d}. [ ] {scheme}"
        
        plan += f"""

{'='*60}

RESEARCH PROCESS FOR EACH SCHEME:
{'='*60}

Step 1: SEARCH ON DATA.GOV.IN
   → Visit: https://data.gov.in
   → Search for: "<scheme_name>"
   → Look for: JSON/CSV datasets
   → If found: Download and save with proper naming

Step 2: SEARCH ON MINISTRY WEBSITE
   → Find the relevant ministry website
   → Navigate to "Schemes" section
   → Look for official scheme page
   → Download guidelines PDF if available

Step 3: SEARCH ON GOOGLE
   → Search: "<scheme_name> official guidelines PDF"
   → Search: "<scheme_name> eligibility benefits"
   → Look for: .gov.in domain results only

Step 4: DOCUMENT IN TEMPLATE
   → Use: python scripts/data_collector.py --mode template --domain {domain}
   → Fill all fields accurately
   → Include official links
   → Verify eligibility criteria

Step 5: CROSS-VERIFY
   → Check on MyScheme portal: https://www.myscheme.gov.in
   → Verify details match official sources
   → Update if any discrepancies

{'='*60}

TIPS:
• Focus on ACTIVE schemes only (check last updated date)
• Prefer Central schemes first (wider applicability)
• State schemes: focus on major states (KA, MH, TN, UP)
• Document source URLs for every piece of information
• If in doubt, mark as "needs_verification" in notes

{'='*60}

PROGRESS TRACKING:
Create a file: research_progress_{domain}.txt
Mark each scheme as:
[ ] Not started
[S] Searched but not found
[F] Found - needs documentation
[D] Documented in template
[V] Verified and saved

{'='*60}
"""
        
        return plan


def main():
    parser = argparse.ArgumentParser(description='MyScheme Reference Tool')
    parser.add_argument('--category', choices=['student', 'startup', 'msme'],
                       help='Category to research')
    parser.add_argument('--checklist', action='store_true',
                       help='Show scheme checklist for category')
    
    args = parser.parse_args()
    
    scraper = MySchemeReference()
    
    if args.category:
        if args.checklist:
            plan = scraper.generate_research_plan(args.category)
            print(plan)
            
            # Save plan to file
            filename = f"research_plan_{args.category}.txt"
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(plan)
            print(f"\n📄 Research plan saved to: {filename}")
        else:
            result = scraper.get_scheme_categories()
    else:
        print("Usage: python myscheme_reference.py --category [student/startup/msme] --checklist")


if __name__ == "__main__":
    print("""
    ╔═══════════════════════════════════════════════════════════╗
    ║       YOJNA AI - MyScheme Reference Tool                  ║
    ║                                                           ║
    ║  Helper tool to identify schemes for manual research     ║
    ╚═══════════════════════════════════════════════════════════╝
    """)
    main()
