"""
MyScheme Scraper - Setup and Usage Guide
"""

# INSTALLATION

# Option 1: Simple Scraper (Recommended - fewer dependencies)
pip install requests beautifulsoup4

# Option 2: Full Scraper with Selenium (for JavaScript-rendered content)
pip install requests beautifulsoup4 selenium webdriver-manager


# USAGE

# 1. Simple HTTP Scraper (Fast)
python myscheme_simple_scraper.py

# 2. Full Scraper with Selenium (Slower but handles JS)
python myscheme_scraper.py


# OUTPUT FILES
# Both scripts save to:
# - ../data/myscheme_*.csv        (CSV format)
# - ../data/myscheme_*.json       (JSON format)

# LOGS
# - myscheme_scraper.log          (Full scraper only)


# WHAT GETS SCRAPED
# - Scheme Name
# - Category/Sector
# - Ministry/Department
# - Description/Eligibility
# - Benefits
# - Official URLs


# TROUBLESHOOTING

# If you get "No schemes found":
# 1. The page structure may have changed - update selectors in the code
# 2. MyScheme may require API authentication
# 3. Try accessing https://www.myscheme.gov.in/api directly

# If Selenium fails:
# 1. Install: pip install webdriver-manager
# 2. Ensure Chrome/Chromium is installed
# 3. Check logs in myscheme_scraper.log


# CUSTOMIZATION

# To modify scraped fields, edit _parse_element() method
# To change output format, edit save_to_csv() or save_to_json() methods
# To add more data sources, extend scrape_all_schemes() method
