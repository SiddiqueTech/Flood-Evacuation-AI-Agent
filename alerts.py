import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv
import os

load_dotenv()

GMAIL = os.getenv("GMAIL_ADDRESS")
PASSWORD = os.getenv("GMAIL_APP_PASSWORD")

def send_alert(to_email, subject, message):
    try:
        msg = MIMEMultipart()
        msg['From'] = GMAIL
        msg['To'] = to_email
        msg['Subject'] = subject
        msg.attach(MIMEText(message, 'plain'))

        server = smtplib.SMTP_SSL('smtp.gmail.com', 465)
        server.login(GMAIL, PASSWORD)
        server.send_message(msg)
        server.quit()

        print(f"✅ Alert successfully sent to {to_email}")
        return True

    except Exception as e:
        print(f"❌ Alert failed: {e}")
        return False

def alert_user(to_email, location, severity, route_info):
    subject = f"🚨 FLOOD EMERGENCY ALERT - {severity}"
    message = f"""
🌊 FLOOD EVACUATION AI AGENT
================================
⚠️  SEVERITY LEVEL: {severity}
📍 YOUR LOCATION: {location}
🗺️  SAFE ROUTE: {route_info}

INSTRUCTIONS:
- Immediately follow the evacuation route
- Take essential documents and medicines
- Do not use flooded roads
- Keep phone charged

Stay Safe! 🙏
================================
    """
    send_alert(to_email, subject, message)

def alert_rescue_team(to_email, location, severity, people_count=1):
    subject = f"🚑 RESCUE NEEDED - {severity} - {location}"
    message = f"""
🚨 RESCUE TEAM ALERT
================================
📍 LOCATION: {location}
⚠️  SEVERITY: {severity}
👥 PEOPLE NEEDING HELP: {people_count}

Please respond immediately!
================================
    """
    send_alert(to_email, subject, message)

def alert_family(to_email, user_name, location, status):
    subject = f"🌊 Flood Update - {user_name} is {status}"
    message = f"""
👨‍👩‍👧 FAMILY SAFETY UPDATE
================================
Your family member: {user_name}
📍 Current Location: {location}
✅ Status: {status}

They are being guided to safety.
================================
    """
    send_alert(to_email, subject, message)