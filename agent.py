# agent.py
from groq import Groq
import os
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))
MODEL = "llama-3.3-70b-versatile"

# ─── 1. MAIN AGENT DECISION MAKER ───────────────────────
def agent_decide(location, weather, severity, distance_km, route_coords):
    print("\n🧠 AI Agent is analyzing the situation...")

    prompt = f"""
    You are an autonomous Flood Evacuation AI Agent for Pakistan.
    Analyze the flood situation and make critical decisions to save lives.

    CURRENT SITUATION:
    - Location: Latitude {location['lat']}, Longitude {location['lon']}
    - City: {weather['city']}
    - Temperature: {weather['temperature']}°C
    - Rainfall: {weather['rainfall_mm']} mm in last hour
    - Wind Speed: {weather['wind_speed']} m/s
    - Weather: {weather['description']}
    - Flood Severity: {severity['level']}
    - Safe Route Distance: {distance_km} km
    - Flood Zones Detected: {len(route_coords)}

    Respond in this exact format:

    DECISION 1 - EVACUATE NOW?
    [YES or NO and why in 1 sentence]

    DECISION 2 - URGENCY LEVEL
    [Rate 1-10 and explain in 1 sentence]

    DECISION 3 - ALERT RESCUE TEAM?
    [YES or NO and why in 1 sentence]

    DECISION 4 - SUPPLIES TO GRAB
    [List exactly 5 essential items]

    DECISION 5 - SAFETY INSTRUCTIONS
    [Give exactly 3 clear instructions]

    DECISION 6 - FAMILY MESSAGE
    [Short message to send to family - max 2 sentences]

    DECISION 7 - NEXT CHECK-IN
    [Exact minutes until agent should recheck]
    """

    response = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        max_tokens=1000
    )

    decision = response.choices[0].message.content
    print("✅ AI Agent has made its decisions!")
    return decision


# ─── 2. AGENT REROUTING DECISION ────────────────────────
def agent_check_reroute(old_route_distance, new_flood_zones, severity):
    print("\n🔄 AI Agent checking if reroute is needed...")

    prompt = f"""
    You are a Flood Evacuation AI Agent monitoring an ongoing evacuation.

    SITUATION UPDATE:
    - Original route distance: {old_route_distance} km
    - New flood zones detected: {new_flood_zones}
    - Current severity: {severity['level']}
    - Urgency score: {severity['urgency']}/10

    Respond in this exact format:

    REROUTE NEEDED?
    [YES or NO]

    REASON:
    [One sentence explanation]

    ACTION:
    [What should happen next - one sentence]
    """

    response = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        max_tokens=300
    )

    decision = response.choices[0].message.content
    print("✅ Reroute decision made!")
    return decision


# ─── 3. GENERATE ALERT MESSAGE ───────────────────────────
def agent_generate_alert(location, severity, distance_km):
    print("\n📝 AI Agent generating alert message...")

    prompt = f"""
    You are a Flood Evacuation AI Agent.
    Generate a short emergency alert for a flood victim.

    DETAILS:
    - Location: Latitude {location['lat']}, Longitude {location['lon']}
    - Severity: {severity['level']}
    - Safe route distance: {distance_km} km
    - Urgency: {severity['urgency']}/10

    Write max 5 sentences. Be urgent but calm.
    Include distance to safety. End with "Stay safe!"
    """

    response = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        max_tokens=200
    )

    message = response.choices[0].message.content
    return message


# ─── 4. TEST FUNCTION ────────────────────────────────────
def test_agent():
    print("\n🧠 AI AGENT BRAIN TEST")
    print("=" * 40)

    test_location = {'lat': 29.1042, 'lon': 70.3298}

    test_weather = {
        'rainfall_mm' : 55,
        'temperature' : 38,
        'humidity'    : 90,
        'wind_speed'  : 12,
        'description' : 'heavy rain',
        'city'        : 'Rajanpur'
    }

    test_severity = {
        'level'        : 'CRITICAL',
        'color'        : 'red',
        'emoji'        : '🔴',
        'message'      : 'Extreme flooding! Evacuate immediately!',
        'evacuate'     : True,
        'alert_rescue' : True,
        'urgency'      : 10
    }

    # Test 1 - Main decision
    print("\n📋 TEST 1: Main Agent Decision")
    print("-" * 40)
    decision = agent_decide(
        location     = test_location,
        weather      = test_weather,
        severity     = test_severity,
        distance_km  = 3.5,
        route_coords = [(29.1050, 70.3310), (29.1070, 70.3320)]
    )
    print(decision)

    # Test 2 - Reroute decision
    print("\n📋 TEST 2: Reroute Decision")
    print("-" * 40)
    reroute = agent_check_reroute(
        old_route_distance = 3.5,
        new_flood_zones    = 4,
        severity           = test_severity
    )
    print(reroute)

    # Test 3 - Alert message
    print("\n📋 TEST 3: Alert Message")
    print("-" * 40)
    alert = agent_generate_alert(
        location    = test_location,
        severity    = test_severity,
        distance_km = 3.5
    )
    print(alert)

    print("\n✅ AI AGENT TEST COMPLETE!")

if __name__ == "__main__":
    test_agent()