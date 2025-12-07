#!/bin/bash

# Set your project variables
PROJECT_ID="ci-cd-479900"
REGION="us-central1"
BUCKET_NAME="${PROJECT_ID}-dataflow-temp" # Must match Terraform output
SUBSCRIPTION="projects/${PROJECT_ID}/subscriptions/job-applications-sub"
TABLE="${PROJECT_ID}:job_analytics.raw_applications"
JOB_NAME="job-application-streaming-job-$(date +%Y%m%d-%H%M%S)"

# Run the Dataflow pipeline
# Use DataflowRunner to run on Google Cloud Dataflow
# Use DirectRunner to run locally for testing

echo "Launching Dataflow job: $JOB_NAME"

python3 streaming_beam.py \
    --runner DataflowRunner \
    --project $PROJECT_ID \
    --region $REGION \
    --input_subscription $SUBSCRIPTION \
    --output_table $TABLE \
    --temp_location gs://$BUCKET_NAME/temp \
    --staging_location gs://$BUCKET_NAME/staging \
    --job_name $JOB_NAME \
    --requirements_file requirements.txt


