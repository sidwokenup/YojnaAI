# 📚 YOJNA AI - Data Collection Guide

## 🎯 Purpose
This guide will help you systematically collect government scheme data from official sources for the YOJNA AI project.

---

## 📋 Quick Start

### Option 1: Automated Search (Recommended First Step)
```bash
# Search for datasets on data.gov.in
python scripts/data_collector.py --mode search --query "scholarship"
python scripts/data_collector.py --mode search --query "startup india"
python scripts/data_collector.py --mode search --query "msme credit"
```

### Option 2: Direct Download (When You Have URLs)
```bash
# Download a specific dataset
python scripts/data_collector.py --mode download --url "https://data.gov.in/download/..."
```

### Option 3: Manual Data Entry (For Schemes Not in Datasets)
```bash
# Create templates for manual entry
python scripts/data_collector.py --mode template --domain student
python scripts/data_collector.py --mode template --domain startup
python scripts/data_collector.py --mode template --domain msme
```

---

## 🗺️ Complete Data Collection Roadmap

### Phase 1: Student Schemes (Week 1)

#### Priority 1: National Scholarship Portal Data
**Target:** 50+ scholarship schemes

**Steps:**
1. Visit: https://data.gov.in/search/site?query=scholarship
2. Look for datasets from:
   - Ministry of Education
   - Ministry of Social Justice and Empowerment
   - Ministry of Minority Affairs
3. Download JSON/CSV files
4. Save as: `data/raw/student_scholarship_nsp_YYYYMMDD.json`

**Key Datasets to Find:**
- ✅ Post Matric Scholarship for SC/ST/OBC
- ✅ Pre Matric Scholarship
- ✅ Merit cum Means Scholarship
- ✅ National Means cum Merit Scholarship
- ✅ INSPIRE Scholarship
- ✅ State-specific scholarships

#### Priority 2: Ministry of Education Schemes
**Target:** 30+ education schemes

**Steps:**
1. Visit: https://data.gov.in/ministry/ministry-education
2. Filter for scholarship and student welfare datasets
3. Download available data
4. Save with proper naming convention

#### Priority 3: State Scholarships
**Target:** 20+ state schemes

**States to Focus On:**
- Karnataka (Vidyasiri, etc.)
- Maharashtra
- Uttar Pradesh
- Tamil Nadu
- West Bengal

---

### Phase 2: Startup Schemes (Week 2)

#### Priority 1: Startup India Seed Fund
**Target:** 15+ startup funding schemes

**Steps:**
1. Visit: https://data.gov.in/search/site?query=startup%20india
2. Visit: https://www.startupindia.gov.in
3. Look for:
   - SISFS (Startup India Seed Fund Scheme)
   - Fund of Funds for Startups
   - Credit Guarantee Schemes

**Manual Collection Required:**
- Visit startupindia.gov.in
- Navigate to "Government Schemes"
- Document each scheme in the template:
  ```bash
  python scripts/data_collector.py --mode template --domain startup
  ```

#### Priority 2: DPIIT Recognition Benefits
**Target:** 10+ schemes

**What to Collect:**
- Tax exemptions (80-IAC)
- IPR benefits
- Public procurement exemption
- Compliance relaxations
- Self-certification benefits

#### Priority 3: Atal Innovation Mission
**Target:** 12+ incubation schemes

**Sources:**
- https://aim.gov.in
- AIM, ATL, AIC schemes
- Mentor of Change program

---

### Phase 3: MSME Schemes (Week 3)

#### Priority 1: Credit and Loans
**Target:** 15+ financial schemes

**Steps:**
1. Visit: https://data.gov.in/ministry/ministry-micro-small-and-medium-enterprises
2. Search for:
   - CGTMSE (Credit Guarantee Trust)
   - MUDRA Loans
   - PMEGP (Prime Minister Employment Generation Programme)

**Key Schemes:**
- ✅ CGTMSE - Collateral-free loans
- ✅ MUDRA - Shishu, Kishore, Tarun
- ✅ PMEGP - 15-35% subsidy
- ✅ ECLGS - Emergency credit

#### Priority 2: Technology Upgradation
**Target:** 10+ schemes

**What to Look For:**
- CLCSS (Credit Linked Capital Subsidy Scheme)
- Technology Upgradation Fund
- ZED Certification scheme
- Quality certification support

#### Priority 3: Export Promotion
**Target:** 8+ schemes

**Sources:**
- Export promotion councils data
- Market development assistance
- Export credit schemes

---

## 🔍 Data Collection Methods

### Method 1: data.gov.in (Primary Source)

**Step-by-Step:**

1. **Navigate to data.gov.in**
   ```
   https://data.gov.in
   ```

2. **Use Search Filters**
   - By Ministry
   - By Sector
   - By Format (prefer JSON)
   - By Frequency (prefer updated data)

3. **Download Process**
   - Click on dataset title
   - Check metadata and description
   - Click "Download" button
   - Choose JSON format if available (CSV acceptable)
   - Save to `data/raw/` with proper naming

4. **Naming Convention**
   ```
   Format: domain_category_source_date.json
   
   Examples:
   - student_scholarship_meity_20260129.json
   - startup_seedfund_dpiit_20260129.json
   - msme_credit_msme_20260129.json
   ```

### Method 2: Ministry Websites (Manual Collection)

**When to Use:** When data.gov.in doesn't have the data

**Process:**

1. **Visit Official Ministry Website**
   - education.gov.in
   - startupindia.gov.in
   - msme.gov.in

2. **Navigate to Schemes Section**
   - Look for "Schemes", "Programs", "Initiatives"

3. **Document Each Scheme**
   - Use the manual entry template
   - Copy all details carefully
   - Note official links

4. **Save Structured Data**
   ```bash
   python scripts/data_collector.py --mode template --domain [student/startup/msme]
   # Fill the generated template
   ```

### Method 3: MyScheme Portal Reference

**Use Case:** Cross-verification and missing schemes

**Process:**

1. Visit: https://www.myscheme.gov.in
2. Browse by category
3. Document scheme names and basic details
4. Use scheme names to search for official data
5. Fill manual templates with verified information

---

## 📊 Data Quality Checklist

For each dataset collected, verify:

- [ ] **Source is Official** - From .gov.in domain
- [ ] **Data is Recent** - Updated within last 2 years
- [ ] **Format is Structured** - JSON or CSV (not PDFs)
- [ ] **Fields are Complete** - Has eligibility, benefits, process
- [ ] **No Duplicates** - Check against existing data
- [ ] **Proper Naming** - Follows convention
- [ ] **Saved in Correct Folder** - data/raw/

---

## 🎯 Target: First 100 Schemes

### Week 1 Goal: 40 Student Schemes
- 25 Central scholarships
- 15 State scholarships

### Week 2 Goal: 30 Startup Schemes  
- 15 Central startup schemes
- 10 State startup schemes
- 5 Incubation schemes

### Week 3 Goal: 30 MSME Schemes
- 15 Credit/loan schemes
- 10 Subsidy schemes
- 5 Export/marketing schemes

---

## 🛠️ Troubleshooting

### Problem: Dataset not in JSON format

**Solution:**
- Download CSV
- Use Python to convert:
  ```python
  import pandas as pd
  df = pd.read_csv('file.csv')
  df.to_json('file.json', orient='records', indent=2)
  ```

### Problem: No datasets on data.gov.in

**Solution:**
- Use Method 2 (Manual collection)
- Create template and fill manually
- Document source URLs for verification

### Problem: Dataset is a PDF

**Solution:**
- Extract using pdfminer.six (already installed)
- Parse into structured format
- Save as JSON using template

### Problem: Duplicate schemes across sources

**Solution:**
- Keep the most detailed version
- Note alternative sources in metadata
- Will be de-duplicated in cleaning phase

---

## 📁 Folder Structure After Collection

```
YojnaAI/
└── data/
    └── raw/
        ├── student_scholarship_nsp_20260129.json
        ├── student_scholarship_education_20260129.json
        ├── student_scholarship_karnataka_20260129.json
        ├── startup_seedfund_startupindia_20260129.json
        ├── startup_incubation_aim_20260129.json
        ├── msme_credit_cgtmse_20260129.json
        ├── msme_subsidy_pmegp_20260129.json
        └── ...
```

---

## ✅ Validation Script

After collecting data, validate using:

```bash
python scripts/validate_downloads.py
```

This will check:
- File formats
- JSON validity
- Required fields
- Data completeness
- Naming conventions

---

## 📞 Support

If you encounter issues:

1. Check this guide first
2. Review error messages
3. Verify file formats and structure
4. Document the issue for debugging

---

## 🎉 Success Metrics

You'll know data collection is complete when:

- ✅ 100+ schemes collected
- ✅ All 3 domains covered (student, startup, MSME)
- ✅ Data in structured JSON format
- ✅ Validation script passes
- ✅ Ready for normalization pipeline

---

**Next Phase:** Once data collection is complete, we'll build the Data Normalization Pipeline to clean and unify all datasets into a master schema.

**Good luck! 🚀**
