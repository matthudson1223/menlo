#!/bin/bash
# GCP Environment Setup for Patent Data Acquisition
# Phase 1: Methane Pyrolysis Patents

set -e  # Exit on error

echo "================================================"
echo "GCP Setup for Patent Data Acquisition"
echo "================================================"

# Check if gcloud is installed
if ! command -v gcloud &> /dev/null; then
    echo "ERROR: gcloud CLI not found. Installing..."
    echo "Please run: curl https://sdk.cloud.google.com | bash"
    echo "Then restart your shell and run this script again."
    exit 1
fi

# Set project variables
echo ""
echo "Please enter your GCP Project ID:"
read -r PROJECT_ID

echo "Please enter your preferred region (e.g., us-central1):"
read -r REGION

# Set default project
gcloud config set project "$PROJECT_ID"
gcloud config set compute/region "$REGION"

echo ""
echo "Enabling required APIs..."
gcloud services enable bigquery.googleapis.com
gcloud services enable storage.googleapis.com
gcloud services enable compute.googleapis.com

# Create GCS bucket for patent data
BUCKET_NAME="${PROJECT_ID}-patent-data"
echo ""
echo "Creating Cloud Storage bucket: ${BUCKET_NAME}"
gsutil mb -l "$REGION" "gs://${BUCKET_NAME}" || echo "Bucket may already exist"

# Create BigQuery dataset
DATASET_NAME="patent_data"
echo ""
echo "Creating BigQuery dataset: ${DATASET_NAME}"
bq mk -d \
    --location="$REGION" \
    --description="Methane pyrolysis patent data for LLM fine-tuning" \
    "${PROJECT_ID}:${DATASET_NAME}" || echo "Dataset may already exist"

# Set up authentication
echo ""
echo "Setting up application default credentials..."
gcloud auth application-default login

echo ""
echo "================================================"
echo "Setup Complete!"
echo "================================================"
echo "Project ID: $PROJECT_ID"
echo "Region: $REGION"
echo "GCS Bucket: gs://${BUCKET_NAME}"
echo "BigQuery Dataset: ${PROJECT_ID}.${DATASET_NAME}"
echo ""
echo "Next steps:"
echo "1. Run the Python data acquisition script"
echo "2. Monitor query costs in BigQuery console"
echo ""
