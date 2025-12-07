terraform {
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 4.0"
    }
  }
}

provider "google" {
  project = var.project_id
  region  = var.region
}

# Enable necessary APIs
resource "google_project_service" "apis" {
  for_each = toset([
    "dataflow.googleapis.com",
    "pubsub.googleapis.com",
    "bigquery.googleapis.com",
    "storage.googleapis.com",
    "logging.googleapis.com",
    "cloudbuild.googleapis.com",
    "sheets.googleapis.com", # Added for Google Sheets
    "drive.googleapis.com"   # Required for Sheets API
  ])
  service            = each.key
  disable_on_destroy = false
}

# --- Cloud Storage (for Dataflow temp/staging) ---
resource "google_storage_bucket" "dataflow_bucket" {
  name          = "${var.project_id}-dataflow-temp"
  location      = var.region
  force_destroy = true
  uniform_bucket_level_access = true
}

# --- Pub/Sub (for Real-time Ingestion) ---
resource "google_pubsub_topic" "job_apps_topic" {
  name = "job-applications-topic"
}

resource "google_pubsub_subscription" "job_apps_sub" {
  name  = "job-applications-sub"
  topic = google_pubsub_topic.job_apps_topic.name

  retain_acked_messages = true
  message_retention_duration = "604800s" # 7 days
}

# --- BigQuery (for Storage) ---
resource "google_bigquery_dataset" "job_analytics" {
  dataset_id    = "job_analytics"
  friendly_name = "Job Application Analytics"
  description   = "Stores real-time job application data"
  location      = "US"
}

resource "google_bigquery_table" "apps_table" {
  dataset_id = google_bigquery_dataset.job_analytics.dataset_id
  table_id   = "raw_applications"
  deletion_protection = false

  # Schema for Job Applications
  schema = <<EOF
[
  {
    "name": "date_applied",
    "type": "DATE",
    "mode": "NULLABLE"
  },
  {
    "name": "company",
    "type": "STRING",
    "mode": "REQUIRED"
  },
  {
    "name": "role",
    "type": "STRING",
    "mode": "NULLABLE"
  },
  {
    "name": "status",
    "type": "STRING",
    "mode": "NULLABLE"
  },
  {
    "name": "location",
    "type": "STRING",
    "mode": "NULLABLE"
  },
  {
    "name": "source",
    "type": "STRING",
    "mode": "NULLABLE"
  },
  {
    "name": "timestamp",
    "type": "TIMESTAMP",
    "mode": "REQUIRED"
  }
]
EOF
}

# --- Service Account for Dataflow & Sheets ---
resource "google_service_account" "pipeline_runner" {
  account_id   = "pipeline-runner"
  display_name = "Pipeline Runner Service Account"
}

# Roles for Pipeline Runner
resource "google_project_iam_member" "dataflow_worker" {
  project = var.project_id
  role    = "roles/dataflow.worker"
  member  = "serviceAccount:${google_service_account.pipeline_runner.email}"
}

resource "google_project_iam_member" "dataflow_object_admin" {
  project = var.project_id
  role    = "roles/storage.objectAdmin"
  member  = "serviceAccount:${google_service_account.pipeline_runner.email}"
}

resource "google_project_iam_member" "dataflow_pubsub_editor" {
  project = var.project_id
  role    = "roles/pubsub.editor"
  member  = "serviceAccount:${google_service_account.pipeline_runner.email}"
}

resource "google_project_iam_member" "dataflow_bq_editor" {
  project = var.project_id
  role    = "roles/bigquery.dataEditor"
  member  = "serviceAccount:${google_service_account.pipeline_runner.email}"
}
