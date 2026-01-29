# 🎯 YOJNA AI - Data Collection Toolkit

## 📦 What's Inside

This toolkit contains everything you need to systematically collect government scheme data for the YOJNA AI project.

### 📁 Files Included

1. **data_sources_inventory.json** - Master inventory of 15+ data sources across 3 domains
2. **data_collector.py** - Automated data collection script
3. **validate_downloads.py** - Data validation and quality checker
4. **myscheme_reference.py** - Reference tool for scheme identification
5. **sample_dataset_structure.json** - Example of ideal data structure
6. **DATA_COLLECTION_GUIDE.md** - Comprehensive step-by-step guide (50+ pages)
7. **DATA_COLLECTION_CHEATSHEET.md** - Quick reference commands

---

## 🚀 Quick Start (5 Minutes)

### Step 1: Setup Your Project Structure
```bash
# Create necessary folders
mkdir -p YojnaAI/data/raw
mkdir -p YojnaAI/scripts
cd YojnaAI

# Copy all files from this toolkit to YojnaAI/scripts/
```

### Step 2: Generate Research Plan
```bash
cd scripts

# Generate checklist for student schemes
python myscheme_reference.py --category student --checklist

# Generate checklist for startup schemes  
python myscheme_reference.py --category startup --checklist

# Generate checklist for MSME schemes
python myscheme_reference.py --category msme --checklist
```

This will create 3 research plan files with checklists of schemes to find.

### Step 3: Start Collecting Data

**Method 1: Search and Download (Automated)**
```bash
# Search for datasets
python data_collector.py --mode search --query "scholarship"

# When you find a download URL, use:
python data_collector.py --mode download --url "PASTE_URL_HERE"
```

**Method 2: Manual Entry (For schemes not in datasets)**
```bash
# Create blank templates
python data_collector.py --mode template --domain student
python data_collector.py --mode template --domain startup
python data_collector.py --mode template --domain msme

# Fill the templates with scheme data from official websites
# Save filled templates in data/raw/
```

### Step 4: Validate Your Progress
```bash
# Check what you've collected
python validate_downloads.py

# Generate detailed report
python validate_downloads.py --report
```

---

## 📊 Data Collection Strategy

### Week 1: Student Schemes (Target: 40 schemes)
**Time: ~10-12 hours total**

**Priority Sources:**
1. **data.gov.in** - Search for "scholarship", "student welfare"
   - Download JSON datasets from Ministry of Education
   - Download SC/ST scholarship data
   - Download state scholarship datasets

2. **National Scholarship Portal**
   - Visit scholarships.gov.in
   - Document major schemes in manual template

3. **State Portals**
   - Karnataka ePass portal (Vidyasiri, etc.)
   - Other major state portals

**Expected Output:** 
- 10-15 dataset files
- 25-30 manually documented schemes
- Total: 40+ schemes

### Week 2: Startup Schemes (Target: 30 schemes)
**Time: ~8-10 hours total**

**Priority Sources:**
1. **Startup India Website**
   - Visit startupindia.gov.in
   - Document SISFS, FFS, and other schemes

2. **Atal Innovation Mission**
   - Visit aim.gov.in
   - Document AIM, AIC, ATL schemes

3. **data.gov.in** - Search for "startup india", "dpiit"

4. **State Startup Policies**
   - Karnataka, Maharashtra, Tamil Nadu

**Expected Output:**
- 5-8 dataset files
- 22-25 manually documented schemes
- Total: 30+ schemes

### Week 3: MSME Schemes (Target: 30 schemes)
**Time: ~8-10 hours total**

**Priority Sources:**
1. **MSME Ministry**
   - Visit msme.gov.in
   - Document major credit and subsidy schemes

2. **data.gov.in** - Search for "msme", "pmegp", "mudra"

3. **Banking Portals**
   - MUDRA scheme details
   - CGTMSE information

**Expected Output:**
- 8-10 dataset files
- 20-22 manually documented schemes
- Total: 30+ schemes

---

## 🎯 Target: 100 Schemes in 3 Weeks

| Domain | Target | Files Expected | Manual Entry |
|--------|--------|----------------|--------------|
| Student | 40 | 10-15 datasets | 25-30 schemes |
| Startup | 30 | 5-8 datasets | 22-25 schemes |
| MSME | 30 | 8-10 datasets | 20-22 schemes |
| **TOTAL** | **100** | **23-33 files** | **67-77 schemes** |

---

## 📋 Daily Workflow (Recommended)

### Morning Session (30-45 minutes)
1. Open data.gov.in
2. Search for 2-3 keywords related to today's domain
3. Download any JSON/CSV datasets found
4. Save with proper naming convention

### Afternoon Session (45-60 minutes)
5. Visit 1-2 ministry websites
6. Find schemes on official pages
7. Copy details into manual templates
8. Save completed templates

### Evening Check (10-15 minutes)
9. Run validation script
10. Check progress toward target
11. Update checklist
12. Plan tomorrow's collection

**Daily Target:** 5-7 schemes/day × 3 weeks = 105-147 schemes (exceeds target!)

---

## 🔍 Where to Find Data

### Primary Sources (Best Quality)

1. **data.gov.in** ⭐⭐⭐⭐⭐
   - Official open data portal
   - JSON/CSV formats
   - Verified government data
   - URL: https://data.gov.in

2. **Ministry Websites** ⭐⭐⭐⭐
   - education.gov.in
   - startupindia.gov.in
   - msme.gov.in
   - Official scheme pages

3. **MyScheme Portal** ⭐⭐⭐
   - Cross-reference tool
   - Scheme discovery
   - URL: https://www.myscheme.gov.in

### How to Search data.gov.in

**For Student Schemes:**
```
Search Terms: scholarship, student welfare, education, sc st scholarship, 
              merit scholarship, national scholarship portal
```

**For Startup Schemes:**
```
Search Terms: startup india, seed fund, sisfs, dpiit, atal innovation,
              fund of funds, startup policy
```

**For MSME Schemes:**
```
Search Terms: msme, pmegp, mudra, cgtmse, eclgs, credit guarantee,
              technology upgradation, export promotion
```

---

## ✅ Quality Checklist

Before moving to next phase, ensure:

- [ ] **100+ schemes collected** (target met)
- [ ] **All 3 domains covered** (student, startup, MSME)
- [ ] **Data in JSON format** (or CSV that can be converted)
- [ ] **Proper naming convention** (domain_category_source_date.json)
- [ ] **Validation passes** (no critical errors)
- [ ] **Essential fields present** (name, eligibility, benefits)
- [ ] **Official sources documented** (links saved)
- [ ] **Files organized** (in data/raw/ folder)

**Validation Command:**
```bash
python scripts/validate_downloads.py --report
```

Expected output should show:
- ✅ 100+ schemes collected
- ✅ Balanced across domains (30-40 each)
- ✅ Validation score: 80%+ files valid

---

## 🛠️ Troubleshooting

### "Can't find datasets on data.gov.in"
**Solution:** Most government scheme data isn't in neat datasets. You'll need to:
1. Use manual template method (70% of collection will be manual)
2. Visit ministry websites directly
3. Document from official scheme pages
4. Cross-verify with MyScheme portal

### "Downloaded CSV instead of JSON"
**Solution:** CSV is fine! We'll convert during cleaning phase.
Just follow naming convention.

### "Scheme information is incomplete"
**Solution:** 
- Document what you have
- Add note in "notes" field: "partial_info_needs_verification"
- We'll enhance during normalization phase

### "Found duplicate schemes"
**Solution:**
- Keep the most detailed version
- Note alternative sources in metadata
- Will be de-duplicated in cleaning

### "Progress is slow"
**Solution:**
- Don't aim for perfection on first pass
- 100 decent schemes > 50 perfect schemes
- We'll clean and enhance in next phase
- Focus on coverage across domains

---

## 📈 Progress Tracking

Use this template to track your progress:

```
COLLECTION PROGRESS TRACKER
===========================

Date: ________

Student Schemes: [____] / 40
  - Datasets downloaded: ___
  - Manual entries: ___
  
Startup Schemes: [____] / 30
  - Datasets downloaded: ___
  - Manual entries: ___

MSME Schemes: [____] / 30
  - Datasets downloaded: ___
  - Manual entries: ___

TOTAL: [____] / 100

Today's Focus: ____________
Tomorrow's Plan: ____________
Blockers: ____________
```

---

## 🎉 Success Criteria

**You're ready for Data Normalization Phase when:**

1. ✅ **Quantity**: 100+ schemes collected
2. ✅ **Quality**: Essential fields present (name, eligibility, benefits)
3. ✅ **Coverage**: All 3 domains represented
4. ✅ **Format**: Data in structured JSON/CSV
5. ✅ **Organization**: Files properly named and organized
6. ✅ **Validation**: Validation script shows green status

---

## 🚀 What's Next?

Once data collection is complete, we move to:

### Phase 2: Data Normalization Pipeline
- Unified schema design
- Data cleaning scripts
- Field standardization
- Master dataset creation
- De-duplication
- Quality enhancement

**Estimated Time:** 1 week

---

## 📞 Need Help?

**Having trouble?**

1. **Read the guide:** DATA_COLLECTION_GUIDE.md has detailed instructions
2. **Check cheatsheet:** DATA_COLLECTION_CHEATSHEET.md for quick commands
3. **See example:** sample_dataset_structure.json shows ideal format
4. **Run validation:** Shows exactly what's missing

**Remember:** This is an iterative process. Don't worry about perfection on first pass!

---

## 🎓 Learning Outcomes

By completing data collection, you'll gain:

✅ Experience with government data sources
✅ Data collection methodology
✅ Manual data curation skills
✅ Understanding of scheme structures
✅ Foundation for AI system development

---

## 💡 Pro Tips

1. **Start with easy wins**: Begin with data.gov.in searches
2. **Use checklists**: Track what you've researched
3. **Save as you go**: Don't lose work
4. **Validate often**: Check progress daily
5. **Document sources**: Always note where data came from
6. **Focus on active schemes**: Check last updated dates
7. **Quality over speed**: Accurate data = better AI

---

## 📚 Additional Resources

- **Official Data Portal**: https://data.gov.in
- **MyScheme Portal**: https://www.myscheme.gov.in
- **Scholarship Portal**: https://scholarships.gov.in
- **Startup India**: https://www.startupindia.gov.in
- **MSME Portal**: https://msme.gov.in

---

**Good Luck! You're building something impactful! 🚀**

**Next milestone:** 100 schemes collected → Data Normalization Pipeline

---

*Generated for YOJNA AI Project - Final Year B.Tech*
*Date: January 29, 2026*
