# Quick Start Guide - Patent Acquisition

**Time to first results**: 30 minutes (if GCP already set up) or 2 hours (fresh setup)

---

## ⚡ Express Setup (Already have GCP)

```bash
# 1. Clone/download files
cd /path/to/project

# 2. Install dependencies
python3 -m venv patent_env
source patent_env/bin/activate
pip install -r requirements.txt

# 3. Set your GCP project
export GCP_PROJECT_ID="menlo-482216"
export GCS_BUCKET_NAME="your-project-id-patent-data"

# 4. Authenticate
gcloud auth application-default login

# 5. Run acquisition
python patent_acquisition.py
```

**That's it!** Results will be in `patent_data_output/`

---

## 🚀 First-Time Setup (No GCP account)

### Step 1: Create GCP Account (10 min)
1. Go to https://cloud.google.com/free
2. Sign up (gets you $300 credit + free tier)
3. Create a project: https://console.cloud.google.com/projectcreate
   - Name it: `methane-patents` or similar
   - Note your Project ID

### Step 2: Install Tools (5 min)

**macOS/Linux:**
```bash
# Install gcloud CLI
curl https://sdk.cloud.google.com | bash
exec -l $SHELL

# Verify
gcloud --version
```

**Windows:**
Download from: https://cloud.google.com/sdk/docs/install

### Step 3: Run Setup Script (5 min)
```bash
./setup_gcp_environment.sh
```

Enter when prompted:
- Project ID: `your-project-id` (from Step 1)
- Region: `us-central1` (or your nearest region)

### Step 4: Install Python Packages (5 min)
```bash
python3 -m venv patent_env
source patent_env/bin/activate  # Windows: patent_env\Scripts\activate
pip install -r requirements.txt
```

### Step 5: Run Acquisition (5-10 min)
```bash
python patent_acquisition.py
```

---

## 🔍 Verify Your Setup

Before running acquisition:
```bash
python preflight_check.py
```

This checks:
- ✅ Python version
- ✅ GCP authentication
- ✅ Required packages
- ✅ API access

---

## 📊 Analyze Your Data

After acquisition completes:
```bash
python analyze_patents.py
```

Generates:
- Summary statistics
- Top assignees and CPC codes
- Temporal trends
- Technical term analysis
- Visualization plots

---

## 🎯 Expected Results

**Dataset size**: 1,500-2,000 patents  
**Time period**: 2004-2024  
**Quality target**: <10% missing abstracts  
**Cost**: $0 (within free tier)

**Output files**:
```
patent_data_output/
├── methane_pyrolysis_patents_YYYYMMDD_HHMMSS.csv      (Human-readable)
├── methane_pyrolysis_patents_YYYYMMDD_HHMMSS.json     (Processing)
├── methane_pyrolysis_patents_YYYYMMDD_HHMMSS.parquet  (Efficient storage)
└── acquisition_summary_YYYYMMDD_HHMMSS.json           (Stats)
```

---

## ❌ Troubleshooting

**"Authentication error"**
```bash
gcloud auth application-default login
```

**"Project not found"**
```bash
gcloud config set project YOUR_PROJECT_ID
```

**"Permission denied"**
```bash
gcloud services enable bigquery.googleapis.com
gcloud services enable storage.googleapis.com
```

**"No patents found"**
- Check your internet connection
- Verify BigQuery API is enabled
- Try reducing limit from 2000 to 1000

---

## 💰 Cost Breakdown

| Item | Amount | Cost |
|------|--------|------|
| BigQuery queries | ~50 GB | $0 (free tier) |
| Cloud Storage | ~1 GB | $0 (free tier) |
| **Total** | | **$0** |

Free tier includes:
- 1 TB BigQuery queries/month
- 5 GB Cloud Storage
- $300 credit (good for 90 days)

---

## 📁 File Structure

```
project/
├── setup_gcp_environment.sh       # GCP setup
├── patent_acquisition.py          # Main pipeline
├── analyze_patents.py             # Data analysis
├── preflight_check.py             # Setup validation
├── requirements.txt               # Dependencies
├── README.md                      # Full documentation
├── QUICK_START.md                 # This file
└── patent_data_output/            # Results (created)
```

---

## 🎓 What These Patents Cover

**Technical areas**:
- Hydrogen production via methane pyrolysis
- Carbon black/graphite production
- Reactor designs (molten metal, plasma, catalytic)
- Process optimization
- Catalyst development

**Typical assignees**:
- Energy companies
- Universities
- Chemical manufacturers
- Carbon black producers
- Hydrogen technology startups

---

## ⏭️ Next Steps (Phase 2)

After Phase 1 completes:
1. Text preprocessing and cleaning
2. Technical term extraction
3. Quality filtering (select best patents)
4. Format for LLM fine-tuning
5. Create training/validation splits

---

## 🆘 Getting Help

**Check logs**:
```bash
tail -f patent_acquisition.log
```

**Test BigQuery access**:
```bash
bq ls
```

**View GCP config**:
```bash
gcloud config list
```

**Check free tier usage**:
https://console.cloud.google.com/billing/

---

## ✅ Success Checklist

Before moving to Phase 2:
- [ ] 1,500+ patents acquired
- [ ] < 10% missing abstracts
- [ ] Date range covers 2004-2024
- [ ] Quality score: PASS
- [ ] Files in 3 formats (CSV/JSON/Parquet)
- [ ] Analysis report generated

---

**Ready to start?**

```bash
# Run preflight check first
python preflight_check.py

# If all checks pass, run acquisition
python patent_acquisition.py

# Then analyze results
python analyze_patents.py
```

**Questions?** Check the full [README.md](README.md) for detailed information.
