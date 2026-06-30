# 🌊 Flood Evacuation AI Agent

An AI-powered Flood Evacuation System that helps users make safe evacuation decisions during flood emergencies by combining real-time weather data, intelligent AI reasoning, safe route generation, interactive maps, and automated email alerts.

---

## 📌 Project Overview

Floods are one of the most common natural disasters and can cause severe damage to lives and property. This project provides an intelligent decision-support system that analyzes weather conditions, estimates flood risk, suggests safe evacuation routes, and sends emergency alerts.

The system combines Artificial Intelligence, real-time weather information, graph-based routing, and map visualization into a single application.

---

## 🚀 Features

- 🌦️ Real-time Weather Analysis
- 🤖 AI-based Evacuation Decision Making
- 🗺️ Safe Route Generation
- 📍 Interactive Flood Map
- 🚨 Flood Risk Classification
- 📧 Automated Email Alerts
- 💻 User-Friendly Streamlit Interface

---

## 🛠️ Technologies Used

| Technology | Purpose |
|------------|---------|
| Python | Core Programming Language |
| Streamlit | Frontend User Interface |
| Groq API | AI Decision Making |
| Llama 3.3 70B Versatile | Large Language Model |
| OpenWeatherMap API | Live Weather Data |
| OSMnx | Road Network Extraction |
| NetworkX | Shortest Path Calculation |
| Folium | Interactive Map Visualization |
| SMTP (Gmail) | Email Alert System |

---

## 🧠 How the System Works

1. User enters a city or location.
2. The system fetches real-time weather data.
3. Rainfall data is analyzed to estimate flood severity.
4. AI evaluates the situation and provides evacuation recommendations.
5. The routing engine finds the safest available path.
6. An interactive map is generated.
7. Emergency email alerts can be sent to users.

---

## 🏗️ System Architecture

```
User Input
     │
     ▼
Streamlit Interface
     │
     ▼
OpenWeatherMap API
     │
     ▼
Flood Severity Analysis
     │
     ▼
Groq AI Agent
     │
     ▼
OSMnx + NetworkX
     │
     ▼
Safe Route Generation
     │
     ▼
Folium Map
     │
     ▼
Email Alert System
```

---

## 📊 Flood Severity Levels

| Rainfall | Risk Level |
|-----------|------------|
| 0 – 15 mm | 🟢 Low |
| 15 – 30 mm | 🟡 Moderate |
| 30 – 50 mm | 🟠 High |
| 50+ mm | 🔴 Critical |

---

## 📂 Project Structure

```
Flood-Evacuation-AI-Agent/
│
├── app.py
├── agent.py
├── flood_data.py
├── routing.py
├── alerts.py
├── requirements.txt
├── README.md
└── assets/
```

---

## ⚙️ Installation

### Clone the Repository

```bash
git clone https://github.com/your-username/Flood-Evacuation-AI-Agent.git
```

### Navigate to Project

```bash
cd Flood-Evacuation-AI-Agent
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Run the Application

```bash
streamlit run app.py
```

---

## 📧 APIs Used

- Groq API
- OpenWeatherMap API
- OpenStreetMap (via OSMnx)

---

## 📸 Screenshots

Add screenshots of:

- Home Page
- Weather Analysis
- Flood Severity
- Safe Route Map
- AI Recommendations
- Email Alert

---

## 🔮 Future Improvements

- Integration with NDMA Flood Data
- NASA Flood Monitoring APIs
- Live Water Level Sensors
- Real Shelter Locations
- A* Pathfinding Algorithm
- Mobile Application
- SMS Notifications
- Live Traffic Integration

---

## 👨‍💻 Author

**Muhammad Siddique**

BS Software Engineering

Semester Project – Artificial Intelligence

---

## 📄 License

This project is developed for educational and learning purposes.

---

## ⭐ If you like this project

Give this repository a ⭐ on GitHub.