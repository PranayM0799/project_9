variable "project_id" {
  description = "The GCP Project ID"
  type        = string
  default     = "ci-cd-479900"
}

variable "region" {
  description = "GCP Region"
  type        = string
  default     = "us-central1"
}

variable "zone" {
  description = "GCP Zone"
  type        = string
  default     = "us-central1-a"
}

