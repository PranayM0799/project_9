# Real-Time Job Application Analytics Pipeline

This project implements a real-time data pipeline on Google Cloud Platform (GCP). It ingests job application data from Google Sheets, processes it using Dataflow (Apache Beam), stores it in BigQuery, and enables visualization in Looker Studio.

## Project Structure

- `infra/`: Terraform code to provision GCP resources (Pub/Sub, BigQuery, GCS, IAM).
- `dataflow/`: Python Apache Beam pipeline code for streaming data processing.
- `scripts/`: Python scripts for Google Sheets ingestion and data backfill.
- `.github/workflows/`: CI/CD pipelines for automated deployment and code quality.

## Prerequisites

1.  **GCP Project**: You are using project ID `ci-cd-479900`.
2.  **Tools**:
    *   [Google Cloud SDK (gcloud)](https://cloud.google.com/sdk/docs/install)
    *   [Terraform](https://developer.hashicorp.com/terraform/install)
    *   [Python 3.8+](https://www.python.org/downloads/)

## Step-by-Step Setup

### 1. Authenticate

Ensure you are authenticated with GCP:

```bash
gcloud auth application-default login
gcloud config set project ci-cd-479900
```

### 2. Infrastructure Setup (Terraform)

We use Terraform to create the Pub/Sub topic, BigQuery table, and GCS bucket.

```bash
cd infra
terraform init
terraform plan
terraform apply
```

Type `yes` when prompted. This will create:
*   Pub/Sub Topic: `job-applications-topic`
*   Pub/Sub Subscription: `job-applications-sub`
*   BigQuery Dataset: `job_analytics`
*   BigQuery Table: `raw_applications`
*   GCS Bucket: `ci-cd-479900-dataflow-temp`

### 3. Load Initial Data from Google Sheets

For the initial backfill of existing data:

```bash
cd scripts
pip install -r requirements.txt
python3 direct_bigquery_load.py
```

This will load all existing rows from your Google Sheet directly into BigQuery.

### 4. Set Up Real-Time Ingestion

To monitor your Google Sheet for new rows and publish them to Pub/Sub:

```bash
cd scripts
python3 ingest_sheet.py
```

This script will:
- Poll your Google Sheet every 10 seconds
- Detect new rows
- Publish them to Pub/Sub for real-time processing
- Keep running until you stop it (Ctrl+C)

### 5. Running the Data Pipeline

Now, we run the Dataflow job to consume the data from Pub/Sub and write it to BigQuery.

```bash
cd dataflow
pip install -r requirements.txt
chmod +x run_job.sh
./run_job.sh
```

This will launch a Streaming Dataflow job on GCP. You can monitor it in the [Dataflow Console](https://console.cloud.google.com/dataflow).

The pipeline will:
- Read messages from Pub/Sub subscription
- Transform and validate the data
- Write to BigQuery table `job_analytics.raw_applications`

### 6. Visualization (Looker Studio)

1.  Go to [Looker Studio](https://lookerstudio.google.com/).
2.  Create a **Blank Report**.
3.  Select **BigQuery** as the data source.
4.  Navigate to `ci-cd-479900` -> `job_analytics` -> `raw_applications`.
5.  Create charts to visualize:
    *   Applications by company
    *   Applications by status (Applied, Interview, Rejected, etc.)
    *   Applications by source (LinkedIn, Company Website, etc.)
    *   Applications over time

## CI/CD

The project includes comprehensive CI/CD pipelines using GitHub Actions:

### Workflows

1. **Terraform Infrastructure** (`.github/workflows/terraform.yml`)
   - Automatically deploys infrastructure changes
   - Runs `terraform plan` on pull requests
   - Runs `terraform apply` on pushes to `main`

2. **Dataflow Pipeline Validation** (`.github/workflows/dataflow.yml`)
   - Validates Dataflow pipeline syntax
   - Checks dependency compatibility
   - Can be manually triggered

3. **Python Code Quality** (`.github/workflows/python-lint.yml`)
   - Lints all Python code
   - Catches syntax errors and code quality issues

### Setup

1. Push this code to a GitHub repository
2. Create a service account for CI/CD:
   ```bash
   gcloud iam service-accounts create github-actions-sa \
       --display-name="GitHub Actions Service Account" \
       --project=ci-cd-479900
   
   gcloud projects add-iam-policy-binding ci-cd-479900 \
       --member="serviceAccount:github-actions-sa@ci-cd-479900.iam.gserviceaccount.com" \
       --role="roles/editor"
   
   gcloud iam service-accounts keys create github-actions-key.json \
       --iam-account=github-actions-sa@ci-cd-479900.iam.gserviceaccount.com
   ```
3. Add a GitHub Secret:
   - Go to **Settings** → **Secrets and variables** → **Actions**
   - Add secret named `GCP_SA_KEY` with the contents of `github-actions-key.json`
4. On every push to `main`, workflows will automatically run

See `.github/workflows/ci-cd-docs.md` for detailed documentation.

## Notes

- **Cost**: This pipeline uses Dataflow Streaming, which can incur costs. Remember to **cancel the Dataflow job** and **stop the generator script** when you are done.
- **Cleanup**: Run `terraform destroy` in the `infra/` directory to remove all resources.
