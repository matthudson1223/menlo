# Phase 1: Patent Data Acquisition - Methane Pyrolysis

**Goal**: Acquire 1,500-2,000 high-quality methane pyrolysis patents from Google Patents Public Data

**Timeline**: 2-3 hours for setup + 10-15 minutes for execution

**Cost**: $0 (within BigQuery free tier)

---

## Overview

This pipeline acquires patent data for methane pyrolysis (turquoise hydrogen) using Google BigQuery's Patents Public Data. The pipeline:

1. Queries patents by CPC classification codes and keywords
2. Filters for US granted patents (2004-present)
3. Extracts title, abstract, claims, assignees, and metadata
4. Validates data quality
5. Saves results in multiple formats (CSV, JSON, Parquet)

### Target Patent Classifications

**Primary CPC Codes:**
- `C01B3/02` - Hydrogen production from hydrocarbons
- `C01B3/24` - Hydrogen by thermocatalytic decomposition  
- `C01B32/05` - Carbon preparation (carbon black)
- `C10G9/00` - Thermal cracking of hydrocarbons

**Keywords:**
- methane pyrolysis, methane decomposition, methane cracking
- turquoise hydrogen, methane thermolysis, carbon black hydrogen

---

## Prerequisites

### 1. Google Cloud Platform Account
- Create a GCP account: https://cloud.google.com/
- Free tier includes: $300 credit + 1 TB BigQuery queries/month
- **No credit card required for free tier**

### 2. Local Environment
- Python 3.8 or higher
- 2 GB free disk space
- Internet connection

### 3. Tools
- gcloud CLI (Google Cloud SDK)
- Git (optional, for version control)

---

## Step-by-Step Setup

### Step 1: Install Google Cloud SDK

**macOS/Linux:**
```bash
curl https://sdk.cloud.google.com | bash
exec -l $SHELL
```

**Windows:**
Download and run: https://cloud.google.com/sdk/docs/install

**Verify installation:**
```bash
gcloud --version
```

### Step 2: Create GCP Project

1. Go to https://console.cloud.google.com/
2. Click "Select a project" → "New Project"
3. Project name: `methane-pyrolysis-patents` (or your choice)
4. Note your Project ID (e.g., `methane-pyrolysis-patents-123456`)

### Step 3: Run GCP Setup Script

```bash
# Make script executable
chmod +x setup_gcp_environment.sh

# Run setup
./setup_gcp_environment.sh
```

**What this does:**
- Enables BigQuery, Storage, and Compute APIs
- Creates a Cloud Storage bucket for data
- Creates a BigQuery dataset
- Sets up authentication

**You'll be prompted for:**
- GCP Project ID: `your-project-id`
- Region: `us-central1` (or nearest region)

### Step 4: Install Python Dependencies

```bash
# Create virtual environment (recommended)
python3 -m venv patent_env
source patent_env/bin/activate  # On Windows: patent_env\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Step 5: Set Environment Variables

```bash
# Add to ~/.bashrc or ~/.zshrc (or set temporarily)
export GCP_PROJECT_ID="your-project-id"
export GCS_BUCKET_NAME="your-project-id-patent-data"
```

Or create a `.env` file:
```bash
echo "GCP_PROJECT_ID=your-project-id" > .env
echo "GCS_BUCKET_NAME=your-project-id-patent-data" >> .env
```

---

## Running the Acquisition Pipeline

### Quick Start

```bash
# Run with default settings (2,000 patents)
python patent_acquisition.py
```

### What Happens:

1. **Cost Estimation** (5 seconds)
   - Estimates data processed and cost
   - Confirms within free tier
   
2. **Query Execution** (2-5 minutes)
   - Searches Google Patents Public Data
   - Filters by CPC codes and keywords
   - Extracts full patent metadata
   
3. **Data Validation** (30 seconds)
   - Checks data quality
   - Identifies missing fields
   - Calculates statistics
   
4. **Save Results** (1-2 minutes)
   - Saves locally (CSV, JSON, Parquet)
   - Uploads to Cloud Storage
   - Generates summary report

### Expected Output

```
patent_data_output/
├── methane_pyrolysis_patents_20241224_143022.csv       # Human-readable
├── methane_pyrolysis_patents_20241224_143022.json      # For processing
├── methane_pyrolysis_patents_20241224_143022.parquet   # Compressed
├── acquisition_summary_20241224_143022.json            # Pipeline stats
└── patent_acquisition.log                              # Detailed logs
```

---

## Data Quality Validation

### Automatic Checks

The pipeline validates:
- **Completeness**: Missing abstracts < 10%
- **Quality**: Average abstract length > 200 characters
- **Coverage**: Date range, assignee diversity
- **Relevance**: Keyword matching in title/abstract

### Manual Review Checklist

After acquisition, verify:

```bash
# Check record count
wc -l patent_data_output/*.csv

# Inspect sample records
head -n 5 patent_data_output/*.csv

# Check for duplicates
cut -d',' -f1 patent_data_output/*.csv | sort | uniq -d
```

### Expected Results

✅ **Good Dataset:**
- 1,500-2,000 unique patents
- Date range: 2004-2024
- Missing abstracts < 5%
- Top assignees: Universities, energy companies, catalyst manufacturers

❌ **Issues to Watch:**
- < 1,000 patents (too restrictive)
- > 50% missing abstracts (data quality)
- All from single assignee (not diverse)

---

## Understanding the Data

### Key Fields

| Field | Description | Use Case |
|-------|-------------|----------|
| `publication_number` | Unique patent ID | Deduplication |
| `title_text` | Patent title | Context understanding |
| `abstract_text` | Technical abstract | Main training data |
| `first_claim` | Primary claim | Technical details |
| `assignee_names` | Patent owners | Domain analysis |
| `cpc_codes` | Classification | Technical categorization |
| `filing_date` | Application date | Temporal trends |

### Sample Patent Record

```json
{
  "publication_number": "US10494255B2",
  "title_text": "Methane pyrolysis reactor with carbon black separation",
  "abstract_text": "A method for producing hydrogen and carbon black through thermal decomposition of methane at temperatures above 1000°C using a molten metal catalyst...",
  "first_claim": "A reactor system comprising: a reaction chamber configured to...",
  "assignee_names": ["Monolith Materials Inc"],
  "cpc_codes": ["C01B3/02", "C01B32/05"],
  "filing_date": "20180315",
  "grant_date": "20191203"
}
```

---

## Cost Breakdown

### BigQuery Costs (First Run)

| Component | Amount | Cost |
|-----------|--------|------|
| Data scanned | ~50 GB | $0 (within 1 TB free tier) |
| Storage | 0 GB | $0 (query only) |
| **Total** | | **$0** |

### Cloud Storage Costs (Ongoing)

| Component | Amount | Monthly Cost |
|-----------|--------|--------------|
| Storage (Standard) | ~1 GB | $0.02 |
| Data egress | Minimal | $0 |
| **Total** | | **~$0.02/month** |

**Note**: First 5 GB in Cloud Storage is free, so likely $0 for this project.

---

## Troubleshooting

### Common Issues

**1. Authentication Error**
```
Error: Could not automatically determine credentials
```
**Solution:**
```bash
gcloud auth application-default login
```

**2. Permission Denied**
```
Error: Permission denied on project
```
**Solution:**
```bash
gcloud projects add-iam-policy-binding PROJECT_ID \
    --member="user:YOUR_EMAIL" \
    --role="roles/bigquery.user"
```

**3. No Patents Found**
```
Retrieved 0 patent records
```
**Solution:** CPC codes may be too restrictive. Modify `CPC_CODES` in script to broaden search.

**4. Query Timeout**
```
Error: Query timeout exceeded
```
**Solution:** Reduce `limit` parameter from 2000 to 1000.

**5. GCS Upload Failed**
```
Warning: GCS upload failed
```
**Solution:** Data is still saved locally. Check bucket permissions or manually upload later.

### Getting Help

1. Check logs: `tail -f patent_acquisition.log`
2. Verify GCP setup: `gcloud config list`
3. Test BigQuery access: `bq ls` (should show datasets)
4. Review BigQuery console: https://console.cloud.google.com/bigquery

---

## Next Steps - Phase 2 Preview

After successful acquisition, Phase 2 will:

1. **Text Preprocessing**
   - Clean HTML/special characters
   - Standardize formatting
   - Extract technical terms

2. **Data Enrichment**
   - Extract reaction conditions (temperature, pressure, catalysts)
   - Identify key materials and process steps
   - Create technical taxonomy

3. **Quality Filtering**
   - Remove low-quality/irrelevant patents
   - Deduplicate similar content
   - Select best examples for fine-tuning

4. **Fine-tuning Preparation**
   - Format for LLM training (prompt-completion pairs)
   - Split into train/validation/test sets
   - Generate synthetic QA pairs

**Target for Phase 2**: 500-1,000 high-quality training examples

---

## Data Governance

### Privacy & Compliance

- ✅ **Public Data**: All patents are public domain
- ✅ **No PII**: No personal information collected
- ✅ **Terms of Service**: Google Patents data is free for research use
- ✅ **Export Controls**: Check for sensitive technologies before sharing

### Citation

If publishing results:
```
Patent data sourced from Google Patents Public Data 
(https://console.cloud.google.com/marketplace/product/google_patents_public_datasets/google-patents-public-data)
Accessed: [DATE]
```

---

## Success Criteria

✅ **Phase 1 Complete When:**
- [ ] 1,500-2,000 patents acquired
- [ ] < 10% missing abstracts
- [ ] Date range: 2004-2024
- [ ] Quality score: PASS
- [ ] Files saved in 3 formats
- [ ] Validation summary generated

**Estimated Total Time**: 3-4 hours (including setup)

---

## Support Resources

- **BigQuery Documentation**: https://cloud.google.com/bigquery/docs
- **Google Patents Public Data**: https://console.cloud.google.com/marketplace/product/google_patents_public_datasets
- **Patent Classification (CPC)**: https://www.cooperativepatentclassification.org/
- **GCP Free Tier**: https://cloud.google.com/free

---

## File Structure Summary

```
.
├── setup_gcp_environment.sh       # GCP configuration script
├── patent_acquisition.py           # Main acquisition pipeline
├── requirements.txt                # Python dependencies
├── README.md                       # This file
└── patent_data_output/             # Output directory (created)
    ├── *.csv                       # Patent data (CSV)
    ├── *.json                      # Patent data (JSON)
    ├── *.parquet                   # Patent data (Parquet)
    ├── acquisition_summary_*.json  # Pipeline statistics
    └── patent_acquisition.log      # Execution logs
```

---

**Ready to start?** Run `./setup_gcp_environment.sh` to begin!
