"""
notify.py — Email Notification Helper
Send pipeline status emails. Called from Jenkins or Python scripts.
Configure SMTP settings via environment variables.
"""
import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# Configure these via environment variables or Jenkins credentials
SMTP_HOST   = os.getenv("SMTP_HOST", "smtp.gmail.com")
SMTP_PORT   = int(os.getenv("SMTP_PORT", "587"))
SMTP_USER   = os.getenv("SMTP_USER", "your_email@gmail.com")
SMTP_PASS   = os.getenv("SMTP_PASS", "your_app_password")
NOTIFY_TO   = os.getenv("NOTIFY_TO", "your_email@gmail.com")

def send_email(subject: str, body: str, to: str = NOTIFY_TO):
    """Send a plain-text notification email."""
    msg = MIMEMultipart()
    msg["From"]    = SMTP_USER
    msg["To"]      = to
    msg["Subject"] = subject
    msg.attach(MIMEText(body, "plain"))

    try:
        with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as server:
            server.starttls()
            server.login(SMTP_USER, SMTP_PASS)
            server.sendmail(SMTP_USER, to, msg.as_string())
        print(f"[notify] ✅ Email sent to {to}: {subject}")
    except Exception as e:
        print(f"[notify] ❌ Email failed: {e}")

def notify_success(pipeline: str, accuracy: float):
    send_email(
        subject=f"✅ [{pipeline}] Pipeline PASSED | Accuracy: {accuracy:.4f}",
        body=(
            f"Pipeline: {pipeline}\n"
            f"Status: SUCCESS\n"
            f"Model Accuracy: {accuracy:.4f}\n\n"
            f"The model has been promoted to the next stage."
        )
    )

def notify_failure(pipeline: str, accuracy: float, threshold: float):
    send_email(
        subject=f"❌ [{pipeline}] Pipeline FAILED | Accuracy: {accuracy:.4f}",
        body=(
            f"Pipeline: {pipeline}\n"
            f"Status: FAILED\n"
            f"Model Accuracy: {accuracy:.4f}\n"
            f"Required Threshold: {threshold}\n\n"
            f"The model did not meet the accuracy threshold and was NOT promoted."
        )
    )

if __name__ == "__main__":
    # Quick test
    send_email("Test Notification", "MLOps notification system is working!")
