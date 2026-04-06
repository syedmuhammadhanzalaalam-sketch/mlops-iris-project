# Jenkins Setup Guide

## Step 1: Install Jenkins Plugins
Go to: Jenkins → Manage Jenkins → Plugins → Available

Install these:
- Pipeline
- Git Plugin
- GitHub Branch Source
- Multibranch Pipeline
- Email Extension Plugin (emailext)
- Credentials Binding Plugin

---

## Step 2: Add Shared Library

Go to: **Jenkins → Manage Jenkins → Configure System → Global Pipeline Libraries**

Click **Add** and fill in:

| Field              | Value                                      |
|--------------------|--------------------------------------------|
| Name               | `mlops-shared-library`                     |
| Default version    | `main`                                     |
| Retrieval method   | Modern SCM → Git                           |
| Project Repository | `https://github.com/YOUR_USERNAME/mlops-iris-project` |
| Library path       | `jenkins/shared-library`                   |

Click **Save**.

---

## Step 3: Create Multi-Branch Pipeline Job

1. Jenkins → New Item
2. Name: `mlops-iris-pipeline`
3. Type: **Multibranch Pipeline**
4. Click OK

In the job configuration:

**Branch Sources → Add Source → GitHub (or Git)**
- Repository URL: `https://github.com/YOUR_USERNAME/mlops-iris-project`
- Credentials: Add your GitHub credentials

**Scan Multibranch Pipeline Triggers:**
- Check "Periodically if not otherwise run" → set to 1 minute (for testing)

**Build Configuration → Mode:** by Jenkinsfile  
**Script Path:** `Jenkinsfile`

Click **Save**.

---

## Step 4: Configure Email Notifications

Go to: **Jenkins → Manage Jenkins → Configure System → Extended E-mail Notification**

| Field              | Value                          |
|--------------------|--------------------------------|
| SMTP server        | `smtp.gmail.com`               |
| SMTP Port          | `587`                          |
| Use TLS            | ✅ Yes                          |
| Username           | `your_email@gmail.com`         |
| Password           | Your Gmail App Password        |

> **Gmail App Password**: Go to Google Account → Security → 2-Step Verification → App passwords → Generate one for "Mail"

Also set **Default Recipients** to your email.

---

## Step 5: Add Credentials in Jenkins

Go to: **Jenkins → Manage Jenkins → Credentials → Global → Add Credentials**

Add these as **Secret text** or **Username with password**:

| ID                  | Description              |
|---------------------|--------------------------|
| `github-credentials`| GitHub username + token  |
| `smtp-credentials`  | Email SMTP password      |

---

## Step 6: Test the Pipeline

### Dev Pipeline
```bash
git checkout dev
git add .
git commit -m "Test dev pipeline"
git push origin dev
# → Jenkins triggers Dev pipeline automatically
```

### Pre-Prod Pipeline
```bash
git checkout main
git merge dev
git push origin main
# → Jenkins triggers Pre-Prod pipeline
```

### Production Pipeline
```bash
git tag v1.0.0
git push origin v1.0.0
# → Jenkins triggers Prod pipeline
```

---

## Verify in MLflow UI

Open: http://localhost:5000

Check:
- Experiments → `iris-dev` → runs logged
- Models → `iris-random-forest` → versions with aliases:
  - `Challenger` (after dev)
  - `Challenger-pre-test` → `Challenger-post-test` (after pre-prod)
  - `Champion` (after prod)
