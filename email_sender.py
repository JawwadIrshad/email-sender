import gspread
from oauth2client.service_account import ServiceAccountCredentials
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import time
from dotenv import load_dotenv
import os
from datetime import datetime

# =========================
# CONFIG
# =========================

load_dotenv()

GMAIL_EMAIL = os.getenv("GMAIL_EMAIL")
GMAIL_APP_PASSWORD = os.getenv("GMAIL_APP_PASSWORD")
SHEET_NAME = os.getenv("SHEET_NAME")
SHEET_ID = os.getenv("GOOGLE_SHEET_ID")

EMAIL_COLUMN = 1
NAME_COLUMN = 2
STATUS_COLUMN = 3
LAST_SENT_COLUMN = 4

DELAY_SECONDS = 600  # 10 minutes

# =========================
# GOOGLE SHEETS AUTH
# =========================
scope = [
    "https://spreadsheets.google.com/feeds",
    "https://www.googleapis.com/auth/drive"
]

creds = ServiceAccountCredentials.from_json_keyfile_name(
    "credentials.json", scope
)

client = gspread.authorize(creds)
sheet = client.open_by_key(SHEET_ID).sheet1


# =========================
# EMAIL FUNCTION
# =========================
def send_email(to_email, name):
    subject = f"Hello {name}, quick message for you"
    body = f"""
Hi {name},

I hope you are doing well.

This is a personalized email sent via Python automation.
Please feel free to reply if you have any questions.

Best regards,
Your Name
"""

    msg = MIMEMultipart()
    msg["From"] = GMAIL_EMAIL
    msg["To"] = to_email
    msg["Subject"] = subject

    msg.attach(MIMEText(body, "plain"))

    server = smtplib.SMTP("smtp.gmail.com", 587)
    server.starttls()
    server.login(GMAIL_EMAIL, GMAIL_APP_PASSWORD)
    server.send_message(msg)
    server.quit()

# =========================
# MAIN LOOP
# =========================
rows = sheet.get_all_values()

for i in range(1, len(rows)):
    email = rows[i][EMAIL_COLUMN - 1].strip()
    name = rows[i][NAME_COLUMN - 1].strip()
    status = rows[i][STATUS_COLUMN - 1].strip()

    if not email:
        continue

    if status.upper() == "SENT":
        continue

    try:
        print(f"Sending email to {email}")
        send_email(email, name)

        sheet.update_cell(i + 1, STATUS_COLUMN, "SENT")
        sheet.update_cell(
            i + 1,
            LAST_SENT_COLUMN,
            datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        )

        print("Email sent successfully.")
        print("Waiting 10 minutes...\n")
        time.sleep(DELAY_SECONDS)

    except Exception as e:
        print(f"Failed to send email to {email}: {e}")
