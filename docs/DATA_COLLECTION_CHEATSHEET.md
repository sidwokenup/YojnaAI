# 🚀 YOJNA AI - Data Collection Quick Reference

## 📋 Quick Commands

### Search for Datasets
```bash
# Student schemes
python scripts/data_collector.py --mode search --query "scholarship"
python scripts/data_collector.py --mode search --query "student welfare"

# Startup schemes  
python scripts/data_collector.py --mode search --query "startup india"
python scripts/data_collector.py --mode search --query "seed fund"

# MSME schemes
python scripts/data_collector.py --mode search --query "msme credit"
python scripts/data_collector.py --mode search --query "PMEGP"
```

### Download Specific Dataset
```bash
python scripts/data_collector.py --mode download --url "PASTE_URL_HERE"
```

### Create Manual Entry Templates
```bash
python scripts/data_collector.py --mode template --domain student
python scripts/data_collector.py --mode template --domain startup
python scripts/data_collector.py --mode template --domain msme
```

### Validate Collected Data
```bash
python scripts/validate_downloads.py
python scripts/validate_downloads.py --report  # Generate detailed report
```

---

## 🔗 Important URLs

### Data Sources
- **data.gov.in**: https://data.gov.in
- **MyScheme Portal**: https://www.myscheme.gov.in
- **Startup India**: https://www.startupindia.gov.in
- **MSME Ministry**: https://msme.gov.in
- **Education Ministry**: https://www.education.gov.in

### Search URLs (Open in Browser)
- Student: https://data.gov.in/search/site?query=scholarship
- Startup: https://data.gov.in/search/site?query=startup%20india
- MSME: https://data.gov.in/ministry/ministry-micro-small-and-medium-enterprises

---

## 📂 File Naming Convention

**Format:** `domain_category_source_date.json`

**Examples:**
```
student_scholarship_nsp_20260129.json
student_scholarship_karnataka_20260129.json
startup_seedfund_startupindia_20260129.json
startup_incubation_aim_20260129.json
msme_credit_cgtmse_20260129.json
msme_subsidy_pmegp_20260129.json
```

**Rules:**
- Always use lowercase
- Use underscores to separate parts
- Date format: YYYYMMDD
- Extension: .json (preferred) or .csv

---

## ✅ Collection Checklist

### Week 1: Student Schemes (Target: 40)
- [ ] NSP Central Scholarships (15 schemes)
- [ ] SC/ST/OBC Scholarships (10 schemes)
- [ ] Merit Scholarships (5 schemes)
- [ ] State Scholarships - Karnataka (5 schemes)
- [ ] State Scholarships - Other states (5 schemes)

### Week 2: Startup Schemes (Target: 30)
- [ ] Startup India Seed Fund (5 schemes)
- [ ] DPIIT Recognition Benefits (5 schemes)
- [ ] Atal Innovation Mission (8 schemes)
- [ ] State Startup Funds (7 schemes)
- [ ] Technology Board Schemes (5 schemes)

### Week 3: MSME Schemes (Target: 30)
- [ ] Credit Schemes - CGTMSE, MUDRA (8 schemes)
- [ ] PMEGP Subsidy (3 schemes)
- [ ] Technology Upgradation (8 schemes)
- [ ] Export Promotion (6 schemes)
- [ ] State MSME Schemes (5 schemes)

---

## 🎯 Daily Workflow

### Morning Routine (30 min)
1. Open data.gov.in in browser
2. Search for 2-3 dataset types
3. Download available JSON/CSV files
4. Save with proper naming in `data/raw/`

### Afternoon Task (60 min)
5. If no datasets available, use manual templates
6. Visit ministry websites
7. Fill templates with scheme information
8. Save completed templates in `data/raw/`

### Evening Validation (15 min)
9. Run validation script
10. Check progress toward 100 schemes
11. Plan next day's collection targets

---

## 💡 Pro Tips

### Finding Good Datasets
✅ **DO:**
- Look for datasets updated in last 2 years
- Prefer JSON over CSV (easier to process)
- Check dataset preview before downloading
- Read dataset description to confirm relevance
- Bookmark good ministry/department pages

❌ **AVOID:**
- Old datasets (>3 years)
- PDF-only sources (hard to parse)
- Unstructured text data
- Datasets without clear field names

### Manual Data Entry
- Always verify information from official sources
- Include official scheme URLs
- Copy eligibility criteria exactly
- Note down application deadlines
- Cross-check with MyScheme portal

### Quality Over Quantity
- 50 high-quality schemes > 100 incomplete schemes
- Ensure each scheme has eligibility + benefits
- Verify official links work
- Document source of information

---

## 🆘 Troubleshooting

### "No datasets found on data.gov.in"
→ Use manual template method
→ Visit ministry websites directly
→ Document from MyScheme portal

### "Downloaded file is CSV, not JSON"
→ Keep it! We'll convert during cleaning phase
→ Just maintain naming convention

### "Dataset has 1000+ schemes but messy structure"
→ Download it anyway
→ Note in comments
→ Will be cleaned in normalization phase

### "Can't find startup/MSME data easily"
→ These are harder to find structured
→ Plan for more manual entry
→ Use ministry websites as primary source

---

## 📊 Progress Tracking

**Current Status:** `___` / 100 schemes collected

**Breakdown:**
- Student: `___` / 40
- Startup: `___` / 30  
- MSME: `___` / 30

**Next Milestone:** First 50 schemes by `________`

---

## 🎉 Success Criteria

You're ready for next phase when:
- ✅ 100+ schemes collected
- ✅ All 3 domains represented
- ✅ Data in JSON format
- ✅ Validation script shows no critical errors
- ✅ Proper naming convention followed
- ✅ Files organized in `data/raw/`

---

## 🚀 What's Next?

After collection complete:
1. **Data Normalization** - Unify all datasets into master schema
2. **RAG System** - Build vector database
3. **Eligibility Engine** - Create reasoning logic
4. **API Development** - Build backend
5. **Frontend** - Create chat interface

---

**Remember:** Quality datasets = Better AI recommendations 🎯

**Need Help?** Refer to `DATA_COLLECTION_GUIDE.md` for detailed instructions.
