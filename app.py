import streamlit as st
import time
import base64
from streamlit.components.v1 import html
from flood_data import assess_flood_situation
from routing import (
    get_road_network,
    mark_flooded_roads,
    find_safe_route,
    get_route_coordinates,
    create_map,
    find_nearest_safe_zone
)
from agent import agent_decide, agent_generate_alert
from alerts import alert_user, alert_rescue_team, alert_family

# ─── PAGE CONFIG ─────────────────────────────
st.set_page_config(
    page_title="Flood Evacuation AI Agent",
    page_icon="🌊",
    layout="wide"
)

# ─── CUSTOM CSS ──────────────────────────────
st.markdown("""
<style>
    /* ===== RESET ALL STREAMLIT DEFAULTS ===== */
    .stApp {
        background: linear-gradient(135deg, #0c0e1a 0%, #1a1a2e 25%, #16213e 50%, #0f3460 75%, #1a1a2e 100%);
    }
    
    .main {
        background: transparent !important;
    }
    
    .block-container {
        background: transparent !important;
    }
    
    /* ===== SIDEBAR ===== */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0f1123 0%, #1a1a3e 50%, #0f1f3a 100%) !important;
        border-right: 1px solid rgba(255, 255, 255, 0.08) !important;
        padding: 20px 15px !important;
    }
    
    /* ===== SIDEBAR TEXT - ALL WHITE ===== */
    section[data-testid="stSidebar"] * {
        color: #ffffff !important;
    }
    
    /* ===== SIDEBAR LABELS ===== */
    section[data-testid="stSidebar"] label {
        color: #e8f0f8 !important;
        font-weight: 600 !important;
        font-size: 14px !important;
        margin-bottom: 4px !important;
    }
    
    /* ===== INPUT FIELDS - MAIN FIX ===== */
    /* Target input elements directly */
    section[data-testid="stSidebar"] input {
        background: rgba(255, 255, 255, 0.15) !important;
        border: 2px solid rgba(255, 255, 255, 0.2) !important;
        border-radius: 8px !important;
        padding: 10px 12px !important;
        font-size: 14px !important;
        font-weight: 600 !important;
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
        opacity: 1 !important;
        caret-color: #ffffff !important;
    }
    
    /* Force input text color with high specificity */
    section[data-testid="stSidebar"] input[type="number"],
    section[data-testid="stSidebar"] input[type="text"],
    section[data-testid="stSidebar"] input[type="email"],
    section[data-testid="stSidebar"] input {
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
        background: rgba(255, 255, 255, 0.15) !important;
        font-weight: 600 !important;
    }
    
    /* Focus state */
    section[data-testid="stSidebar"] input:focus {
        border-color: #667eea !important;
        box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.3) !important;
        background: rgba(255, 255, 255, 0.25) !important;
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
    }
    
    /* Placeholder */
    section[data-testid="stSidebar"] input::placeholder {
        color: #8888aa !important;
        -webkit-text-fill-color: #8888aa !important;
        font-weight: 400 !important;
    }
    
    /* Number input arrows */
    section[data-testid="stSidebar"] .stNumberInput button {
        background: rgba(255, 255, 255, 0.1) !important;
        border: 1px solid rgba(255, 255, 255, 0.15) !important;
        color: #ffffff !important;
    }
    
    section[data-testid="stSidebar"] .stNumberInput button:hover {
        background: rgba(255, 255, 255, 0.2) !important;
    }
    
    /* ===== SIDEBAR OTHER ===== */
    section[data-testid="stSidebar"] .stMarkdown p {
        color: #d0d8e8 !important;
        font-size: 14px !important;
        line-height: 1.6 !important;
    }
    
    section[data-testid="stSidebar"] hr {
        border-color: rgba(255, 255, 255, 0.1) !important;
        margin: 15px 0 !important;
    }
    
    .sidebar-title {
        color: #ffffff !important;
        font-weight: bold !important;
        font-size: 20px !important;
        text-align: center !important;
        padding: 12px !important;
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        display: block !important;
        margin-bottom: 15px !important;
    }
    
    /* ===== MAIN CONTENT ===== */
    .main * {
        color: #e8e8e8 !important;
    }
    
    .main h1, .main h2, .main h3, .main h4, .main h5, .main h6 {
        color: #ffffff !important;
        font-weight: 600 !important;
    }
    
    .main p, .main li, .main div, .main span {
        color: #d0d8e8 !important;
    }
    
    /* ===== GLASS CARDS ===== */
    .card {
        background: rgba(255, 255, 255, 0.08) !important;
        backdrop-filter: blur(10px);
        -webkit-backdrop-filter: blur(10px);
        border: 1px solid rgba(255, 255, 255, 0.12) !important;
        border-radius: 15px !important;
        padding: 25px !important;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3) !important;
        margin: 10px 0 !important;
        transition: transform 0.3s ease, box-shadow 0.3s ease;
    }
    
    .card:hover {
        transform: translateY(-5px);
        box-shadow: 0 15px 40px rgba(0, 0, 0, 0.4);
        background: rgba(255, 255, 255, 0.12) !important;
    }
    
    .card h4 {
        color: #ffffff !important;
        font-weight: 600 !important;
    }
    
    .card p {
        color: #d0d8e8 !important;
    }
    
    /* ===== METRIC CARDS ===== */
    .metric-card {
        background: rgba(255, 255, 255, 0.06) !important;
        backdrop-filter: blur(10px);
        -webkit-backdrop-filter: blur(10px);
        border: 1px solid rgba(255, 255, 255, 0.1) !important;
        border-radius: 15px !important;
        padding: 20px !important;
        text-align: center !important;
        box-shadow: 0 8px 25px rgba(0, 0, 0, 0.2) !important;
        transition: transform 0.3s ease, box-shadow 0.3s ease;
    }
    
    .metric-card:hover {
        transform: scale(1.05);
        box-shadow: 0 12px 35px rgba(0, 0, 0, 0.3);
    }
    
    .metric-value {
        font-size: 32px !important;
        font-weight: bold !important;
        margin: 10px 0 !important;
        color: #ffffff !important;
    }
    
    .metric-label {
        font-size: 14px !important;
        opacity: 0.85 !important;
        text-transform: uppercase !important;
        letter-spacing: 1px !important;
        color: #b0c0d0 !important;
    }
    
    /* ===== HEADER ===== */
    .header-container {
        background: linear-gradient(135deg, rgba(102, 126, 234, 0.25) 0%, rgba(118, 75, 162, 0.25) 100%) !important;
        backdrop-filter: blur(20px);
        -webkit-backdrop-filter: blur(20px);
        border: 1px solid rgba(255, 255, 255, 0.15) !important;
        border-radius: 20px !important;
        padding: 40px !important;
        text-align: center !important;
        margin-bottom: 30px !important;
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.3) !important;
    }
    
    .header-title {
        font-size: 48px !important;
        font-weight: bold !important;
        margin: 0 !important;
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 50%, #4facfe 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-shadow: none;
    }
    
    .header-subtitle {
        font-size: 20px !important;
        opacity: 0.9 !important;
        margin-top: 10px !important;
        color: #d0d0d0 !important;
        -webkit-text-fill-color: #d0d0d0;
    }
    
    /* ===== STATUS INDICATORS ===== */
    .status-critical {
        background: linear-gradient(135deg, rgba(240, 147, 251, 0.3) 0%, rgba(245, 87, 108, 0.3) 100%) !important;
        backdrop-filter: blur(10px);
        border: 1px solid rgba(245, 87, 108, 0.3) !important;
        padding: 15px !important;
        border-radius: 10px !important;
        color: #ffffff !important;
        font-weight: bold !important;
        animation: pulse 2s infinite;
    }
    
    .status-warning {
        background: linear-gradient(135deg, rgba(255, 236, 210, 0.2) 0%, rgba(252, 182, 159, 0.2) 100%) !important;
        backdrop-filter: blur(10px);
        border: 1px solid rgba(252, 182, 159, 0.3) !important;
        padding: 15px !important;
        border-radius: 10px !important;
        color: #fdcb6e !important;
        font-weight: bold !important;
    }
    
    .status-success {
        background: linear-gradient(135deg, rgba(168, 224, 99, 0.2) 0%, rgba(86, 171, 47, 0.2) 100%) !important;
        backdrop-filter: blur(10px);
        border: 1px solid rgba(86, 171, 47, 0.3) !important;
        padding: 15px !important;
        border-radius: 10px !important;
        color: #00b894 !important;
        font-weight: bold !important;
    }
    
    @keyframes pulse {
        0% { opacity: 1; transform: scale(1); }
        50% { opacity: 0.85; transform: scale(1.01); }
        100% { opacity: 1; transform: scale(1); }
    }
    
    /* ===== BUTTON ===== */
    .stButton > button {
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%) !important;
        color: white !important;
        border: none !important;
        padding: 16px 30px !important;
        font-size: 18px !important;
        font-weight: bold !important;
        border-radius: 50px !important;
        box-shadow: 0 8px 25px rgba(245, 87, 108, 0.3) !important;
        transition: all 0.3s ease !important;
        width: 100% !important;
        text-transform: uppercase !important;
        letter-spacing: 1px !important;
        white-space: normal !important;
        word-wrap: break-word !important;
        line-height: 1.4 !important;
        min-height: 60px !important;
        height: auto !important;
    }
    
    .stButton > button:hover {
        transform: translateY(-3px) !important;
        box-shadow: 0 12px 35px rgba(245, 87, 108, 0.5) !important;
        background: linear-gradient(135deg, #f5576c 0%, #f093fb 100%) !important;
    }
    
    /* ===== BADGES ===== */
    .badge {
        display: inline-block !important;
        padding: 5px 15px !important;
        border-radius: 20px !important;
        font-size: 12px !important;
        font-weight: bold !important;
        text-transform: uppercase !important;
        letter-spacing: 0.5px !important;
    }
    
    .badge-critical {
        background: rgba(245, 87, 108, 0.3) !important;
        color: #ff6b81 !important;
        border: 1px solid rgba(245, 87, 108, 0.2) !important;
    }
    
    .badge-warning {
        background: rgba(253, 203, 110, 0.2) !important;
        color: #fdcb6e !important;
        border: 1px solid rgba(253, 203, 110, 0.2) !important;
    }
    
    .badge-success {
        background: rgba(0, 184, 148, 0.2) !important;
        color: #55efc4 !important;
        border: 1px solid rgba(0, 184, 148, 0.2) !important;
    }
    
    /* ===== MAP PLACEHOLDER ===== */
    .map-placeholder {
        background: rgba(255, 255, 255, 0.04) !important;
        backdrop-filter: blur(10px);
        border: 2px dashed rgba(255, 255, 255, 0.1) !important;
        border-radius: 15px !important;
        padding: 50px !important;
        text-align: center !important;
        transition: all 0.3s ease;
    }
    
    .map-placeholder p {
        color: #a0aab8 !important;
    }
    
    .map-placeholder:hover {
        background: rgba(255, 255, 255, 0.06) !important;
        border-color: rgba(255, 255, 255, 0.2) !important;
    }
    
    /* ===== PRE/CODE ===== */
    pre, code {
        background: rgba(0, 0, 0, 0.3) !important;
        backdrop-filter: blur(10px);
        border: 1px solid rgba(255, 255, 255, 0.08) !important;
        border-radius: 8px !important;
        padding: 15px !important;
        color: #d0d8e8 !important;
    }
    
    /* ===== PROGRESS BAR ===== */
    .stProgress > div > div > div {
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%) !important;
    }
    
    /* ===== SCROLLBAR ===== */
    ::-webkit-scrollbar {
        width: 8px;
        height: 8px;
    }
    
    ::-webkit-scrollbar-track {
        background: rgba(255, 255, 255, 0.05);
        border-radius: 10px;
    }
    
    ::-webkit-scrollbar-thumb {
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        border-radius: 10px;
    }
    
    ::-webkit-scrollbar-thumb:hover {
        background: linear-gradient(135deg, #f5576c 0%, #f093fb 100%);
    }
    
    /* ===== ALERT BOXES ===== */
    .stAlert {
        background: rgba(255, 255, 255, 0.06) !important;
        backdrop-filter: blur(10px) !important;
        border: 1px solid rgba(255, 255, 255, 0.1) !important;
    }
    
    .stAlert * {
        color: #e8e8e8 !important;
    }
    
    .stAlert div {
        color: #ffffff !important;
    }
    
    .stMarkdown {
        color: #d0d8e8 !important;
    }
    
    .stMarkdown h1, .stMarkdown h2, .stMarkdown h3 {
        color: #ffffff !important;
    }
    
    div[data-testid="stSidebarUserContent"] {
        color: #ffffff !important;
    }
    
    .css-1d391kg, .css-1lcbmhc {
        background: transparent !important;
    }
    
    .st-emotion-cache-1y4p8pa {
        color: #ffffff !important;
    }
</style>

<!-- JAVASCRIPT TO FORCE INPUT TEXT COLOR -->
<script>
    // Function to fix input text color
    function fixInputColors() {
        // Get all input elements in sidebar
        const sidebar = document.querySelector('section[data-testid="stSidebar"]');
        if (sidebar) {
            const inputs = sidebar.querySelectorAll('input');
            inputs.forEach(function(input) {
                // Force text color to white
                input.style.color = '#ffffff';
                input.style.webkitTextFillColor = '#ffffff';
                input.style.backgroundColor = 'rgba(255, 255, 255, 0.15)';
                input.style.opacity = '1';
                console.log('Fixed input:', input);
            });
        }
    }
    
    // Run immediately
    fixInputColors();
    
    // Run again after a short delay
    setTimeout(fixInputColors, 500);
    
    // Also run when any DOM changes occur
    const observer = new MutationObserver(function() {
        fixInputColors();
    });
    observer.observe(document.body, {
        childList: true,
        subtree: true
    });
</script>
""", unsafe_allow_html=True)

# ─── HEADER ───────────────────────────────────
st.markdown("""
<div class="header-container">
    <h1 class="header-title">🌊 Flood Evacuation AI Agent</h1>
    <p class="header-subtitle">🇵🇰 Pakistan Emergency Response System</p>
</div>
""", unsafe_allow_html=True)

# ─── SIDEBAR ──────────────────────────────────
with st.sidebar:
    st.markdown('<div class="sidebar-title">📍 Location Settings</div>', unsafe_allow_html=True)
    
    lat = st.number_input("🌐 Latitude", value=31.5204, format="%.6f", help="Enter your current latitude")
    lon = st.number_input("🌐 Longitude", value=74.3587, format="%.6f", help="Enter your current longitude")
    
    st.markdown("---")
    st.markdown("👤 **Personal Information**")
    
    user_name = st.text_input("Your Name", value="Muhammad Siddique")
    user_email = st.text_input("📧 Your Email", value="msiddiquemrafique015@gmail.com")
    family_email = st.text_input("👨‍👩‍👦 Family Email", value="siddiquerafique946@gmail.com")
    rescue_email = st.text_input("🚑 Rescue Email", value="chaudharysaifullah099@gmail.com")
    city_name = st.text_input("🏙️ City Name", value="Lahore, Pakistan")
    
    st.markdown("---")
    st.markdown('<p style="color: #a8b8d0; font-size: 13px;">⚡ <strong>System Status</strong>: Active</p>', unsafe_allow_html=True)

# ─── MAIN CONTENT ────────────────────────────
activate = st.button("🚨 ACTIVATE FLOOD EVACUATION AGENT", type="primary", use_container_width=True)

if activate:
    
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    status_text.text("🔍 Analyzing flood situation...")
    progress_bar.progress(20)
    time.sleep(0.5)
    
    with st.spinner("Fetching weather data..."):
        assessment = assess_flood_situation(lat, lon)
        weather = assessment["weather"]
        severity = assessment["severity"]
        flooded = assessment["flooded_areas"]
    
    level = severity["level"]
    
    if level == "CRITICAL":
        st.markdown(f"""
        <div class="status-critical">
            ⚠️ {severity['emoji']} {severity['message']}
        </div>
        """, unsafe_allow_html=True)
    elif level in ["HIGH", "MODERATE"]:
        st.markdown(f"""
        <div class="status-warning">
            ⚡ {severity['emoji']} {severity['message']}
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div class="status-success">
            ✅ {severity['emoji']} {severity['message']}
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("### 📊 Weather Metrics")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f"""
        <div class="metric-card" style="background: linear-gradient(135deg, rgba(79, 172, 254, 0.2) 0%, rgba(0, 242, 254, 0.2) 100%) !important; border: 1px solid rgba(79, 172, 254, 0.2) !important;">
            <div class="metric-label">🌧️ Rainfall</div>
            <div class="metric-value">{weather['rainfall_mm']} mm</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div class="metric-card" style="background: linear-gradient(135deg, rgba(240, 147, 251, 0.2) 0%, rgba(245, 87, 108, 0.2) 100%) !important; border: 1px solid rgba(245, 87, 108, 0.2) !important;">
            <div class="metric-label">🌡️ Temperature</div>
            <div class="metric-value">{weather['temperature']} °C</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
        <div class="metric-card" style="background: linear-gradient(135deg, rgba(102, 126, 234, 0.2) 0%, rgba(118, 75, 162, 0.2) 100%) !important; border: 1px solid rgba(102, 126, 234, 0.2) !important;">
            <div class="metric-label">💨 Wind Speed</div>
            <div class="metric-value">{weather['wind_speed']} m/s</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown(f"""
        <div class="metric-card" style="background: linear-gradient(135deg, rgba(67, 233, 123, 0.2) 0%, rgba(56, 249, 215, 0.2) 100%) !important; border: 1px solid rgba(67, 233, 123, 0.2) !important;">
            <div class="metric-label">🌊 Flood Zones</div>
            <div class="metric-value">{len(flooded)}</div>
        </div>
        """, unsafe_allow_html=True)
    
    status_text.text("🧭 Calculating safe route...")
    progress_bar.progress(40)
    time.sleep(0.5)
    
    st.markdown("### 🧭 Route Navigation")
    
    with st.spinner("Calculating route..."):
        G = get_road_network(city_name)
        if flooded and len(flooded) > 0:
            G = mark_flooded_roads(G, flooded)
        end_lat, end_lon = find_nearest_safe_zone(G, lat, lon)
        route, distance = find_safe_route(G, lat, lon, end_lat, end_lon)
    
    progress_bar.progress(60)
    time.sleep(0.5)
    
    if route:
        st.markdown(f"""
        <div class="card">
            <h4 style="color: #ffffff !important;">🟢 Safe Route Found</h4>
            <p style="font-size: 18px; color: #d0d8e8 !important;"><strong>Distance:</strong> {distance} km</p>
            <span class="badge badge-success">Safe Route</span>
        </div>
        """, unsafe_allow_html=True)
        
        route_coords = get_route_coordinates(G, route)
        map_file = create_map(
            start=(lat, lon),
            end=(end_lat, end_lon),
            route_coords=route_coords,
            flooded_areas=flooded
        )
        
        with open(map_file, "r", encoding="utf-8") as f:
            st.components.v1.html(f.read(), height=500)
    else:
        st.markdown("""
        <div class="card">
            <h4 style="color: #ffffff !important;">⚠️ No Perfect Route Found</h4>
            <p style="color: #d0d8e8 !important;">Showing nearest safe zone location</p>
            <span class="badge badge-warning">Partial Route</span>
        </div>
        """, unsafe_allow_html=True)
        route_coords = []
        distance = 0
    
    progress_bar.progress(80)
    time.sleep(0.5)
    
    status_text.text("🧠 AI making decisions...")
    
    st.markdown("### 🧠 AI Decision Log")
    decisions = agent_decide(
        location={'lat': lat, 'lon': lon},
        weather=weather,
        severity=severity,
        distance_km=distance,
        route_coords=route_coords
    )
    
    st.markdown(f"""
    <div class="card">
        <pre style="font-family: 'Courier New', monospace; margin: 0; white-space: pre-wrap; color: #d0d8e8 !important; background: rgba(0,0,0,0.3) !important;">
            {decisions}
        </pre>
    </div>
    """, unsafe_allow_html=True)
    
    progress_bar.progress(90)
    time.sleep(0.5)
    
    status_text.text("📧 Sending alerts...")
    
    st.markdown("### 📧 Alert Status")
    
    col1, col2, col3 = st.columns(3)
    
    if user_email:
        alert_user(user_email, f"{lat},{lon}", level, f"{distance} km")
        with col1:
            st.markdown("""
            <div class="card" style="text-align: center;">
                <h3 style="font-size: 40px; color: #ffffff !important;">✅</h3>
                <p style="color: #d0d8e8 !important;"><strong>User Alert</strong></p>
                <p style="font-size: 12px; opacity: 0.7; color: #a0aab8 !important;">Sent to your email</p>
            </div>
            """, unsafe_allow_html=True)
    
    if family_email:
        alert_family(family_email, user_name, city_name, level)
        with col2:
            st.markdown("""
            <div class="card" style="text-align: center;">
                <h3 style="font-size: 40px; color: #ffffff !important;">👨‍👩‍👦</h3>
                <p style="color: #d0d8e8 !important;"><strong>Family Alert</strong></p>
                <p style="font-size: 12px; opacity: 0.7; color: #a0aab8 !important;">Notification sent</p>
            </div>
            """, unsafe_allow_html=True)
    
    if severity.get("alert_rescue") and rescue_email:
        alert_rescue_team(rescue_email, f"{lat},{lon}", level, 1)
        with col3:
            st.markdown("""
            <div class="card" style="text-align: center;">
                <h3 style="font-size: 40px; color: #ffffff !important;">🚑</h3>
                <p style="color: #d0d8e8 !important;"><strong>Rescue Team</strong></p>
                <p style="font-size: 12px; opacity: 0.7; color: #a0aab8 !important;">Emergency alert sent</p>
            </div>
            """, unsafe_allow_html=True)
    
    progress_bar.progress(100)
    status_text.text("✅ Evacuation assessment complete!")
    time.sleep(0.5)
    
    st.markdown("### 📋 Evacuation Summary")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown(f"""
        <div class="card" style="text-align: center;">
            <h4 style="color: #ffffff !important;">⚠️ Severity</h4>
            <p style="font-size: 28px; font-weight: bold; margin: 10px 0; color: {'#ff6b81' if level == 'CRITICAL' else '#fdcb6e' if level in ['HIGH', 'MODERATE'] else '#55efc4'} !important;">{level}</p>
            <span class="badge badge-{'critical' if level == 'CRITICAL' else 'warning' if level in ['HIGH', 'MODERATE'] else 'success'}">
                {level}
            </span>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div class="card" style="text-align: center;">
            <h4 style="color: #ffffff !important;">📍 Distance</h4>
            <p style="font-size: 28px; font-weight: bold; margin: 10px 0; color: #55efc4 !important;">{distance} km</p>
            <span class="badge badge-success">To Safe Zone</span>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
        <div class="card" style="text-align: center;">
            <h4 style="color: #ffffff !important;">🌊 Flood Zones</h4>
            <p style="font-size: 28px; font-weight: bold; margin: 10px 0; color: #fdcb6e !important;">{len(flooded)}</p>
            <span class="badge badge-warning">Identified</span>
        </div>
        """, unsafe_allow_html=True)
    
    st.balloons()
    
    st.markdown("""
    <div style="background: linear-gradient(135deg, rgba(102, 126, 234, 0.3) 0%, rgba(118, 75, 162, 0.3) 100%);
                backdrop-filter: blur(10px);
                border: 1px solid rgba(255, 255, 255, 0.12);
                border-radius: 15px;
                padding: 20px;
                text-align: center;
                margin-top: 20px;">
        <h3 style="color: #ffffff !important;">✅ Evacuation Assessment Complete</h3>
        <p style="color: #d0d8e8 !important;">Stay safe! Follow the recommended route and alerts.</p>
    </div>
    """, unsafe_allow_html=True)

else:
    st.markdown("""
    <div class="card" style="text-align: center;">
        <h2 style="color: #ffffff !important;">👈 Ready for Action</h2>
        <p style="font-size: 16px; color: #d0d8e8 !important;">Enter your location details in the sidebar and click the button to activate the flood evacuation system.</p>
        <p style="font-size: 14px; color: #a0aab8 !important;">🛡️ Your safety is our priority</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("""
    <div class="map-placeholder">
        <p style="font-size: 48px; margin: 0;">🗺️</p>
        <p style="color: #b0b8c8 !important; font-weight: bold; margin: 10px 0;">Map will appear here after activation</p>
        <p style="color: #8898b0 !important; font-size: 14px;">The AI will analyze flood data and find the safest route</p>
    </div>
    """, unsafe_allow_html=True)