# CI/CD Pipeline Documentation

This project includes automated CI/CD pipelines using GitHub Actions for infrastructure and code quality checks.

## Workflows

### 1. Terraform Infrastructure (`terraform.yml`)
**Purpose**: Automatically deploy infrastructure changes to GCP

**Triggers**:
- Push to `main` branch when files in `infra/` change
- Pull requests to `main` branch (plan only, no apply)

**Steps**:
1. Authenticates to GCP using service account key
2. Initializes Terraform
3. Validates Terraform formatting
4. Runs `terraform plan` (shows what will change)
5. Runs `terraform apply` (only on push to main)

**Required Secret**: `GCP_SA_KEY`
- Service account JSON key with permissions to create/manage GCP resources
- Should have roles: `roles/editor` or `roles/owner` on the GCP project

### 2. Dataflow Pipeline Validation (`dataflow.yml`)
**Purpose**: Validate Dataflow pipeline code before deployment

**Triggers**:
- Push to `main` branch when files in `dataflow/` change
- Pull requests to `main` branch
- Manual trigger via GitHub Actions UI

**Steps**:
1. Sets up Python environment
2. Installs Apache Beam dependencies
3. Validates pipeline syntax
4. Checks dependency compatibility

### 3. Python Code Quality (`python-lint.yml`)
**Purpose**: Ensure code quality and catch syntax errors

**Triggers**:
- Push to `main` branch when Python files change
- Pull requests to `main` branch

**Steps**:
1. Installs linting tools (flake8, pylint)
2. Lints all Python code in `scripts/` and `dataflow/`
3. Reports errors and warnings

## Setup Instructions

### 1. Push Code to GitHub
```bash
git init
git add .
git commit -m "Initial commit with CI/CD"
git remote add origin <your-github-repo-url>
git push -u origin main
```

### 2. Create Service Account for CI/CD
```bash
# Create service account
gcloud iam service-accounts create github-actions-sa \
    --display-name="GitHub Actions Service Account" \
    --project=ci-cd-479900

# Grant necessary permissions
gcloud projects add-iam-policy-binding ci-cd-479900 \
    --member="serviceAccount:github-actions-sa@ci-cd-479900.iam.gserviceaccount.com" \
    --role="roles/editor"

# Create and download key
gcloud iam service-accounts keys create github-actions-key.json \
    --iam-account=github-actions-sa@ci-cd-479900.iam.gserviceaccount.com \
    --project=ci-cd-479900
```

### 3. Add GitHub Secret
1. Go to your GitHub repository
2. Navigate to **Settings** → **Secrets and variables** → **Actions**
3. Click **New repository secret**
4. Name: `GCP_SA_KEY`
5. Value: Copy the entire contents of `github-actions-key.json`
6. Click **Add secret**

### 4. Verify Workflows
1. Go to **Actions** tab in your GitHub repository
2. You should see workflows listed
3. Push a change to `infra/` directory to trigger Terraform workflow
4. Check the workflow run status

## Workflow Status Badges

Add these badges to your README.md:

```markdown
![Terraform CI](https://github.com/YOUR_USERNAME/YOUR_REPO/workflows/Terraform%20Infrastructure/badge.svg)
![Dataflow Validation](https://github.com/YOUR_USERNAME/YOUR_REPO/workflows/Dataflow%20Pipeline%20Deployment/badge.svg)
![Python Lint](https://github.com/YOUR_USERNAME/YOUR_REPO/workflows/Python%20Code%20Quality/badge.svg)
```

## Notes

- **Terraform Apply**: Only runs on pushes to `main` branch, not on pull requests (safety)
- **Manual Triggers**: Dataflow workflow can be manually triggered from GitHub Actions UI
- **Cost**: CI/CD workflows run on GitHub's free tier (2000 minutes/month for private repos)
- **Security**: Never commit service account keys to the repository. Always use GitHub Secrets.

