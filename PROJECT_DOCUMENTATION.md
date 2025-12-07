# Job Application Analytics Pipeline - Project Documentation

## 📋 Overview

This project implements a **real-time data pipeline** on Google Cloud Platform (GCP) that automatically ingests job application data from Google Sheets, processes it using Apache Beam (Dataflow), and stores it in BigQuery for analytics and visualization.

### What It Does

1. **Data Ingestion**: Monitors a Google Sheet for new job application entries
2. **Real-Time Processing**: Streams data through Pub/Sub and processes it with Dataflow
3. **Data Storage**: Stores all data in BigQuery for analysis
4. **Automated Deployment**: CI/CD pipelines automatically deploy infrastructure changes

### Key Features

- ✅ Real-time data ingestion from Google Sheets
- ✅ Scalable streaming pipeline using Apache Beam
- ✅ Automated infrastructure provisioning with Terraform
- ✅ CI/CD pipelines for automated deployments
- ✅ Direct BigQuery loading for initial data backfill
- ✅ All 7 data columns properly mapped and validated

---

## 🏗️ Technical Architecture

### System Components

```
Google Sheets → Pub/Sub → Dataflow → BigQuery → Looker Studio
     ↓
  (Real-time monitoring)
```

### GCP Services Used

| Service | Purpose |
|---------|---------|
| **Pub/Sub** | Message queue for real-time data streaming |
| **Dataflow** | Apache Beam pipeline for data transformation |
| **BigQuery** | Data warehouse for analytics |
| **Cloud Storage** | Temporary storage for Dataflow jobs |
| **Terraform** | Infrastructure as Code (IaC) |
| **IAM** | Service accounts and permissions |

### Data Flow

1. **Ingestion Script** (`scripts/ingest_sheet.py`)
   - Polls Google Sheet every 10 seconds
   - Detects new rows
   - Publishes JSON messages to Pub/Sub topic

2. **Pub/Sub Topic** (`job-applications-topic`)
   - Receives messages from ingestion script
   - Buffers messages for processing

3. **Dataflow Pipeline** (`dataflow/streaming_beam.py`)
   - Consumes messages from Pub/Sub subscription
   - Transforms and validates data:
     - Parses dates (handles multiple formats)
     - Validates required fields (company)
     - Formats timestamps
     - Strips whitespace
   - Writes to BigQuery

4. **BigQuery Table** (`job_analytics.raw_applications`)
   - Stores all processed data
   - Schema: date_applied, company, role, status, location, source, timestamp

### Data Schema

| Column | Type | Mode | Description |
|--------|------|------|-------------|
| `date_applied` | DATE | NULLABLE | Date when application was submitted |
| `company` | STRING | REQUIRED | Company name |
| `role` | STRING | NULLABLE | Job title/role |
| `status` | STRING | NULLABLE | Application status (Applied, Interview, etc.) |
| `location` | STRING | NULLABLE | Job location |
| `source` | STRING | NULLABLE | Where the job was found (LinkedIn, etc.) |
| `timestamp` | TIMESTAMP | REQUIRED | When the record was processed |

### Project Structure

```
Project_09/
├── .github/
│   └── workflows/
│       ├── terraform.yml          # Infrastructure CI/CD
│       ├── dataflow.yml           # Dataflow validation
│       └── python-lint.yml        # Code quality checks
├── infra/
│   ├── main.tf                   # Terraform infrastructure
│   └── variables.tf              # Terraform variables
├── dataflow/
│   ├── streaming_beam.py         # Apache Beam pipeline
│   ├── run_job.sh               # Pipeline launcher
│   └── requirements.txt         # Python dependencies
├── scripts/
│   ├── ingest_sheet.py          # Real-time ingestion
│   ├── backfill_sheet.py        # Initial data load via Pub/Sub
│   ├── direct_bigquery_load.py  # Direct BigQuery loader
│   └── requirements.txt         # Python dependencies
└── README.md                    # Setup instructions
```

---

## 🔄 CI/CD Pipeline

### Workflows Overview

The project includes **3 automated workflows** that run on GitHub Actions:

#### 1. Terraform Infrastructure (`terraform.yml`)

**Purpose**: Automatically deploy infrastructure changes to GCP

**Triggers**:
- Push to `main` branch when `infra/` files change
- Pull requests to `main` (plan only, no apply)

**Steps**:
1. Authenticates to GCP using `GCP_SA_KEY` secret
2. Initializes Terraform
3. Validates code formatting (`terraform fmt -check`)
4. Shows planned changes (`terraform plan`)
5. Applies changes automatically (`terraform apply`) - only on push to main

**Required Secret**: `GCP_SA_KEY` (Service account JSON key)

#### 2. Dataflow Pipeline Validation (`dataflow.yml`)

**Purpose**: Validate Dataflow pipeline code before deployment

**Triggers**:
- Push to `main` when `dataflow/` files change
- Pull requests to `main`
- Manual trigger via GitHub Actions UI

**Steps**:
1. Sets up Python 3.10 environment
2. Installs Apache Beam dependencies
3. Validates pipeline syntax
4. Checks dependency compatibility

#### 3. Python Code Quality (`python-lint.yml`)

**Purpose**: Ensure code quality and catch errors early

**Triggers**:
- Push to `main` when Python files change
- Pull requests to `main`

**Steps**:
1. Installs linting tools (flake8, pylint)
2. Lints all Python code in `scripts/` and `dataflow/`
3. Reports errors and warnings

### CI/CD Setup Status

✅ **Repository**: https://github.com/PranayM0799/project_9  
✅ **Service Account**: `github-actions-sa@ci-cd-479900.iam.gserviceaccount.com`  
✅ **GitHub Secret**: `GCP_SA_KEY` (configured)  
✅ **IAM Permissions**: `roles/editor` on GCP project

### How It Works

1. **Developer pushes code** to GitHub
2. **GitHub Actions detects** changes in relevant directories
3. **Workflows run automatically**:
   - Terraform: Plans/applies infrastructure changes
   - Dataflow: Validates pipeline code
   - Python: Checks code quality
4. **Results visible** in GitHub Actions tab

### Viewing Workflow Runs

- **All workflows**: https://github.com/PranayM0799/project_9/actions
- **Terraform workflow**: Runs on infrastructure changes
- **Dataflow workflow**: Runs on pipeline code changes
- **Python lint workflow**: Runs on Python file changes

---

## 📊 Current Status

### Data in BigQuery

- **Total Rows**: 906
- **Unique Companies**: 721
- **Unique Statuses**: 5
- **All Columns**: Properly mapped and validated

### Running Components

- ✅ **Dataflow Job**: Running (streaming pipeline active)
- ✅ **BigQuery Table**: Populated with all data
- ✅ **Infrastructure**: All resources provisioned
- ✅ **CI/CD**: Fully configured and active

### Google Sheet Configuration

- **Sheet ID**: `1-CPcEPbrr1-jA1-ea-ubt2LS3yi6_VxhYpgjpZxRAzc`
- **Range**: `Sheet1!A3:F` (starts from row 3, skips headers)
- **Columns**: Date, Role, Company, Source, Status, URL

---

## 🚀 Quick Start

### Prerequisites

- GCP Project: `ci-cd-479900`
- Google Cloud SDK installed
- Terraform installed
- Python 3.8+
- Access to the Google Sheet

### Initial Setup

1. **Authenticate to GCP**:
   ```bash
   gcloud auth application-default login
   gcloud config set project ci-cd-479900
   ```

2. **Deploy Infrastructure**:
   ```bash
   cd infra
   terraform init
   terraform apply
   ```

3. **Load Initial Data**:
   ```bash
   cd scripts
   pip install -r requirements.txt
   python3 direct_bigquery_load.py
   ```

4. **Start Real-Time Ingestion**:
   ```bash
   python3 ingest_sheet.py
   ```

5. **Launch Dataflow Pipeline**:
   ```bash
   cd ../dataflow
   pip install -r requirements.txt
   ./run_job.sh
   ```

### Monitoring

- **Dataflow Jobs**: https://console.cloud.google.com/dataflow
- **BigQuery**: https://console.cloud.google.com/bigquery
- **Pub/Sub**: https://console.cloud.google.com/cloudpubsub
- **GitHub Actions**: https://github.com/PranayM0799/project_9/actions

---

## 🔐 Security & Best Practices

### Service Accounts

- **Pipeline Runner**: `pipeline-runner@ci-cd-479900.iam.gserviceaccount.com`
  - Used by ingestion scripts
  - Has Google Sheets read access

- **GitHub Actions**: `github-actions-sa@ci-cd-479900.iam.gserviceaccount.com`
  - Used by CI/CD workflows
  - Has Editor role for Terraform operations

### Secrets Management

- ✅ Service account keys are in `.gitignore`
- ✅ GitHub secrets used for CI/CD authentication
- ✅ Never commit sensitive files to repository

### Data Privacy

- All data stored in GCP project `ci-cd-479900`
- Access controlled via IAM roles
- No data leaves GCP environment

---

## 📝 Key Scripts

### `scripts/ingest_sheet.py`
- Monitors Google Sheet for new rows
- Publishes to Pub/Sub every 10 seconds
- Deduplicates rows to avoid reprocessing

### `scripts/backfill_sheet.py`
- One-time script to load all existing data
- Publishes all rows to Pub/Sub for processing

### `scripts/direct_bigquery_load.py`
- Direct BigQuery loader (bypasses Pub/Sub)
- Used for initial data backfill
- Handles date parsing and validation

### `dataflow/streaming_beam.py`
- Apache Beam streaming pipeline
- Transforms and validates data
- Writes to BigQuery with error handling

---

## 🛠️ Troubleshooting

### Data Not Appearing in BigQuery

1. Check Dataflow job status: `gcloud dataflow jobs list`
2. Check Pub/Sub subscription: `gcloud pubsub subscriptions describe job-applications-sub`
3. Verify ingestion script is running: `ps aux | grep ingest_sheet`
4. Check BigQuery table: `bq query "SELECT COUNT(*) FROM job_analytics.raw_applications"`

### CI/CD Not Working

1. Verify GitHub secret exists: Check repository settings
2. Check workflow logs: GitHub Actions tab
3. Verify service account permissions: GCP IAM console
4. Ensure workflows are enabled: GitHub Actions settings

### Date Parsing Issues

- The pipeline handles multiple date formats
- Invalid dates are set to NULL
- Check logs for date parsing warnings

---

## 📈 Next Steps

1. **Visualization**: Connect Looker Studio to BigQuery
2. **Monitoring**: Set up alerts for pipeline failures
3. **Scaling**: Optimize Dataflow pipeline for larger volumes
4. **Analytics**: Create BigQuery views for common queries

---

## 📞 Support

- **Repository**: https://github.com/PranayM0799/project_9
- **GCP Project**: ci-cd-479900
- **Documentation**: See `README.md` for detailed setup instructions

---

*Last Updated: December 2025*

