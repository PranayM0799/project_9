# Job Application Analytics Pipeline - Project Documentation

## Overview

This project is a real-time data pipeline on Google Cloud Platform (GCP) that automatically reads job application data from Google Sheets, processes it, and stores it in BigQuery for analytics.

**What it does:**
- Monitors Google Sheet for new job applications
- Streams data through Pub/Sub
- Processes data with Dataflow (Apache Beam)
- Stores everything in BigQuery

---

## How the Project is Built

### Architecture Flow

```
Google Sheets → Pub/Sub → Dataflow → BigQuery
```

1. **Google Sheets** - Source of job application data
2. **Pub/Sub** - Message queue for real-time streaming
3. **Dataflow** - Processes and transforms the data
4. **BigQuery** - Final storage for analytics

### Components

**Infrastructure (Terraform)**
- Pub/Sub topic: `job-applications-topic`
- Pub/Sub subscription: `job-applications-sub`
- BigQuery dataset: `job_analytics`
- BigQuery table: `raw_applications`
- Cloud Storage bucket: `ci-cd-479900-dataflow-temp`

**Scripts**
- `ingest_sheet.py` - Monitors Google Sheet and publishes to Pub/Sub
- `backfill_sheet.py` - Loads all existing data via Pub/Sub
- `direct_bigquery_load.py` - Directly loads data to BigQuery (for initial load)
- `streaming_beam.py` - Dataflow pipeline that processes messages

**Data Schema**
- `date_applied` (DATE) - When application was submitted
- `company` (STRING, REQUIRED) - Company name
- `role` (STRING) - Job title
- `status` (STRING) - Application status
- `location` (STRING) - Job location
- `source` (STRING) - Where job was found (LinkedIn, etc.)
- `timestamp` (TIMESTAMP) - When record was processed

---

## IAM Permissions

### Service Accounts Created

**1. pipeline-runner@ci-cd-479900.iam.gserviceaccount.com**
- Purpose: Used by ingestion scripts to read Google Sheets
- Permissions: Google Sheets API read access
- Key file: `scripts/sheets-sa-key.json`

**2. github-actions-sa@ci-cd-479900.iam.gserviceaccount.com**
- Purpose: Used by GitHub Actions for CI/CD
- Permissions: `roles/editor` on GCP project
- Key file: `github-actions-key.json` (stored as GitHub secret)

### IAM Roles Granted

- **Editor Role**: Granted to `github-actions-sa` for Terraform operations
- **BigQuery Data Editor**: For writing data to BigQuery
- **Pub/Sub Publisher**: For publishing messages
- **Service Account User**: For Dataflow jobs

---

## Tools Used

**Infrastructure**
- **Terraform** - Infrastructure as Code for GCP resources
- **Google Cloud SDK (gcloud)** - Command-line tool for GCP

**Data Processing**
- **Apache Beam** - Data processing framework
- **Google Dataflow** - Managed Apache Beam service
- **Python 3.8+** - Programming language for scripts

**CI/CD**
- **GitHub Actions** - Automated workflows
- **Git** - Version control

**APIs Enabled**
- `dataflow.googleapis.com`
- `pubsub.googleapis.com`
- `bigquery.googleapis.com`
- `storage.googleapis.com`
- `sheets.googleapis.com`
- `drive.googleapis.com`

---

## Project Structure

```
Project_09/
├── .github/workflows/     # CI/CD workflows
│   ├── terraform.yml      # Infrastructure deployment
│   ├── dataflow.yml       # Pipeline validation
│   └── python-lint.yml   # Code quality
├── infra/                 # Terraform code
│   ├── main.tf
│   └── variables.tf
├── dataflow/              # Apache Beam pipeline
│   ├── streaming_beam.py
│   └── run_job.sh
└── scripts/               # Python scripts
    ├── ingest_sheet.py
    ├── backfill_sheet.py
    └── direct_bigquery_load.py
```

---

## CI/CD Setup

**Repository**: https://github.com/PranayM0799/project_9

**Workflows:**
1. **Terraform** - Deploys infrastructure automatically on push
2. **Dataflow Validation** - Checks pipeline code
3. **Python Linting** - Validates code quality

**GitHub Secret**: `GCP_SA_KEY` (contains service account JSON key)

---

## Current Status

- **Total Rows in BigQuery**: 906
- **Unique Companies**: 721
- **Dataflow Job**: Running
- **All Infrastructure**: Deployed and active
- **CI/CD**: Configured and working

---

## GCP Project Details

- **Project ID**: `ci-cd-479900`
- **Region**: `us-central1`
- **Google Sheet ID**: `1-CPcEPbrr1-jA1-ea-ubt2LS3yi6_VxhYpgjpZxRAzc`

---

*Last Updated: December 2025*
