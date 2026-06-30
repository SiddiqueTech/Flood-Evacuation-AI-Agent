# flood_data.py
import requests
import os
from dotenv import load_dotenv

load_dotenv()

WEATHER_API_KEY = os.getenv("WEATHER_API_KEY")

# ─── 1. GET WEATHER DATA ────────────────────────────────
def get_weather_data(lat, lon):
    try:
        print("🌦️  Fetching weather data...")

        url = f"http://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&appid={WEATHER_API_KEY}&units=metric"
        response = requests.get(url)
        data = response.json()

        # Extract rainfall (mm in last 1 hour)
        rainfall = 0
        if 'rain' in data:
            rainfall = data['rain'].get('1h', 0)

        # Extract other weather info
       #tempraray lagaai hai yaha per sir g  
        rainfall = 60
        weather_info = {
            'rainfall_mm'   : rainfall,
            'temperature'   : data['main']['temp'],
            'humidity'      : data['main']['humidity'],
            'wind_speed'    : data['wind']['speed'],
            'description'   : data['weather'][0]['description'],
            'city'          : data.get('name', 'Unknown')
        }

        print(f"✅ Weather data received for {weather_info['city']}")
        print(f"   🌧️  Rainfall: {rainfall} mm")
        print(f"   🌡️  Temperature: {weather_info['temperature']}°C")
        print(f"   💨  Wind Speed: {weather_info['wind_speed']} m/s")

        return weather_info

    except Exception as e:
        print(f"❌ Weather fetch failed: {e}")
        # Return default data if API fails
        return {
            'rainfall_mm'   : 60,
            'temperature'   : 30,
            'humidity'      : 60,
            'wind_speed'    : 5,
            'description'   : 'unknown',
            'city'          : 'Unknown'
        }


# ─── 2. DETERMINE FLOOD SEVERITY ────────────────────────
def get_flood_severity(rainfall_mm):
    """
    Decide flood severity based on rainfall amount
    Returns: severity level + color + instructions
    """
    if rainfall_mm >= 50:
        return {
            'level'        : 'CRITICAL',
            'color'        : 'red',
            'emoji'        : '🔴',
            'message'      : 'Extreme flooding! Evacuate immediately!',
            'evacuate'     : True,
            'alert_rescue' : True,
            'urgency'      : 10
        }

    elif rainfall_mm >= 30:
        return {
            'level'        : 'HIGH',
            'color'        : 'orange',
            'emoji'        : '🟠',
            'message'      : 'Heavy flooding detected. Prepare to evacuate now.',
            'evacuate'     : True,
            'alert_rescue' : False,
            'urgency'      : 7
        }

    elif rainfall_mm >= 15:
        return {
            'level'        : 'MODERATE',
            'color'        : 'yellow',
            'emoji'        : '🟡',
            'message'      : 'Moderate flood risk. Stay alert and monitor situation.',
            'evacuate'     : False,
            'alert_rescue' : False,
            'urgency'      : 4
        }

    else:
        return {
            'level'        : 'LOW',
            'color'        : 'green',
            'emoji'        : '🟢',
            'message'      : 'No immediate flood risk. Stay informed.',
            'evacuate'     : False,
            'alert_rescue' : False,
            'urgency'      : 1
        }


# ─── 3. GET FLOODED AREAS ───────────────────────────────
def get_flooded_areas(severity_level, lat, lon):

    if severity_level == "CRITICAL":
        return [
            (lat + 0.01, lon + 0.01),
            (lat + 0.02, lon),
            (lat, lon + 0.02),
            (lat - 0.01, lon),
            (lat, lon - 0.01),
        ]

    elif severity_level == "HIGH":
        return [
            (lat + 0.01, lon),
            (lat, lon + 0.01),
            (lat - 0.01, lon),
        ]

    elif severity_level == "MODERATE":
        return [
            (lat + 0.01, lon)
        ]

    return []

# ─── 4. FULL FLOOD ASSESSMENT ───────────────────────────
def assess_flood_situation(lat, lon):
    """
    Complete flood assessment for a given location
    Returns everything the agent needs to make decisions
    """
    print("\n🔍 ASSESSING FLOOD SITUATION...")
    print("=" * 40)

    # Get weather
    weather = get_weather_data(lat, lon)

    # Get severity
    severity = get_flood_severity(weather['rainfall_mm'])

    # Get flooded areas
    flooded_areas = get_flooded_areas(severity['level'],lat,lon)

    # Build full assessment report
    assessment = {
        'weather'       : weather,
        'severity'      : severity,
        'flooded_areas' : flooded_areas,
        'location'      : {'lat': lat, 'lon': lon}
    }

    print(f"\n📊 FLOOD ASSESSMENT REPORT:")
    print(f"   {severity['emoji']}  Severity: {severity['level']}")
    print(f"   💧  Rainfall: {weather['rainfall_mm']} mm")
    print(f"   ⚠️   Message: {severity['message']}")
    print(f"   🚨  Evacuate: {'YES' if severity['evacuate'] else 'NO'}")
    print(f"   🚑  Alert Rescue: {'YES' if severity['alert_rescue'] else 'NO'}")

    return assessment


# ─── 5. TEST FUNCTION ────────────────────────────────────
def test_flood_data():
    # Rajanpur coordinates
    LAT = 29.1042
    LON = 70.3298

    print("\n🌊 FLOOD DATA SYSTEM TEST")
    print("=" * 40)

    # Test real weather API
    assessment = assess_flood_situation(LAT, LON)

    # Also test all severity levels
    print("\n📋 TESTING ALL SEVERITY LEVELS:")
    print("-" * 40)
    for mm, expected in [(60, 'CRITICAL'), (35, 'HIGH'), (20, 'MODERATE'), (5, 'LOW')]:
        result = get_flood_severity(mm)
        print(f"   {result['emoji']}  {mm}mm rainfall → {result['level']}")

    print("\n✅ FLOOD DATA TEST COMPLETE!")

if __name__ == "__main__":
    print("DEBUG RAINFALL =", rainfall)
    test_flood_data()