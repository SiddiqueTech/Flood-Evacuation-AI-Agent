# test_alerts.py
from alerts import send_alert, alert_user, alert_rescue_team, alert_family

print("Testing email alerts...")

# Test 1 - Basic alert
send_alert(
    to_email="siddiquerafique946@gmail.com",  # apni email likho
    subject="🧪 Test Alert",
    message="Flood Agent email system kaam kar raha hai! ✅"
)

# Test 2 - User evacuation alert
alert_user(
    to_email="siddiquerafique946@gmail.com",
    location="Sahiwal, Punjab",
    severity="CRITICAL",
    route_info="Main Road → Bridge Road → Safe Zone (5.2 km)"
)

# Test 3 - Family alert
alert_family(
    to_email="msiddiquemrafique015@gmail.com",
    user_name="Muhammad Siddique",
    location="Sahiwal, Punjab",
    status="Safe - Being Evacuated"
)

print("All tests done - check your email! 📧")