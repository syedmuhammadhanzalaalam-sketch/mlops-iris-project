# MLOps Deployment Project – Full Guide

## Project Overview
- **Dataset**: Iris Dataset
- **Model**: Random Forest Classifier
- **MLflow**: Model tracking, registry, aliases
- **Jenkins**: Multi-branch pipeline with Shared Library
- **Pipelines**: Dev → Pre-prod → Prod

---

## 📁 Project Structure

```
mlops-project/
├── src/
│   ├── ingest.py          # Data ingestion
│   ├── train.py           # Model training
│   ├── test.py            # Model testing
│   └── deploy.py          # Model deployment (Flask API)
├── jenkins/
│   └── shared-library/
│       └── vars/
│           ├── devPipeline.groovy
│           ├── preProdPipeline.groovy
│           └── prodPipeline.groovy
├── Jenkinsfile            # Multi-branch pipeline entry
├── config/
│   └── email_config.py    # Email notification config
├── scripts/
│   └── setup.sh           # One-time environment setup
├── requirements.txt
└── README.md
```

---

## 🚀 Step-by-Step Setup

### Step 1: GitHub Repository
1. Create a new GitHub repo (e.g., `mlops-iris-project`)
2. Create branches: `dev`, `main`
3. Tags will be used for production releases (e.g., `v1.0.0`)

```bash
git init
git remote add origin https://github.com/YOUR_USERNAME/mlops-iris-project.git
git checkout -b dev
git add .
git commit -m "Initial commit"
git push -u origin dev
git checkout -b main
git push -u origin main
```

### Step 2: Install Requirements
```bash
bash scripts/setup.sh
```

### Step 3: Start MLflow Server
```bash
mlflow server --host 0.0.0.0 --port 5000 --backend-store-uri sqlite:///mlflow.db --default-artifact-root ./mlruns
```

### Step 4: Configure Jenkins
1. Install Jenkins plugins: **Pipeline**, **Git**, **Email Extension**, **Multibranch Pipeline**
2. Create a **Multibranch Pipeline** job
3. Point it to your GitHub repo
4. Add Shared Library in Jenkins → Manage Jenkins → Configure System

### Step 5: Configure Email
- Set SMTP in Jenkins → Manage Jenkins → Configure System → Email Notification
- Or edit `config/email_config.py` with your SMTP settings

---

## 🔄 Pipeline Flow

| Trigger              | Pipeline     | Alias Used           |
|----------------------|--------------|----------------------|
| Push to `dev`        | Dev Pipeline | Challenger           |
| Merge to `main`      | Pre-Prod     | Challenger-pre-test → Challenger-post-test |
| Tag `v*` on commit   | Prod         | Champion             |

---

## ✅ Alias Lifecycle
```
Dev:     train → register → alias: Challenger
Pre-Prod: load Challenger → test → alias: Challenger-pre-test → Challenger-post-test  
Prod:    load Challenger-post-test → alias: Champion
```
