import streamlit as st
import json
from datetime import datetime
from openai import OpenAI

# Initialize OpenAI client
client = OpenAI()

# Page config
st.set_page_config(
    page_title="Student Health Monitor",
    page_icon="🎓",
    layout="wide"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .alert-critical { background-color: #ff4b4b; color: white; padding: 10px; border-radius: 5px; margin: 5px 0; }
    .alert-warning { background-color: #ffa726; color: white; padding: 10px; border-radius: 5px; margin: 5px 0; }
    .metric-card { background-color: #f0f2f6; padding: 15px; border-radius: 10px; margin: 5px 0; }
</style>
""", unsafe_allow_html=True)

# Initialize session state for chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

def get_student_health_data():
    """Simulate Apple Watch + screen time data"""
    return {
        "heart_rate": st.session_state.get("heart_rate", 85),
        "heart_rate_variability": st.session_state.get("hrv", 35),
        "steps_today": st.session_state.get("steps", 2100),
        "hours_slept_last_night": st.session_state.get("sleep", 5.5),
        "sleep_quality": "poor" if st.session_state.get("sleep", 5.5) < 6 else "good",
        "stand_hours": st.session_state.get("stand_hours", 3),
        "current_time": datetime.now().strftime("%H:%M"),
        "screen_time_today_hours": st.session_state.get("screen_time", 7.5),
        "app_usage": {
            "VSCode": 3.5,
            "Chrome": 2.5,
            "Slack": 1.0,
            "Instagram": 0.5
        },
        "last_meal": st.session_state.get("last_meal", "6 hours ago"),
        "water_intake_glasses": st.session_state.get("water", 2),
        "caffeine_drinks_today": st.session_state.get("caffeine", 4),
        "calendar_events": [
            {"time": "09:00", "event": "Lecture - Machine Learning", "duration": 2},
            {"time": "14:00", "event": "Group Project Meeting", "duration": 1.5},
            {"time": "18:00", "event": "Hackathon Submission", "duration": 0}
        ],
        "assignments_due": [
            {"name": "CS Assignment", "due": "Tomorrow 11:59 PM"},
            {"name": "Essay Draft", "due": "In 3 days"}
        ]
    }

def get_weekly_trends():
    return {
        "avg_sleep_hours": 5.8,
        "avg_screen_time": 8.2,
        "avg_steps": 3500,
        "stress_trend": "increasing",
        "most_productive_time": "10:00-12:00",
        "energy_dips": ["14:00-15:00", "22:00-23:00"]
    }

def check_alerts(health_data):
    alerts = []
    if health_data['hours_slept_last_night'] < 5:
        alerts.append(("critical", "🚨 CRITICAL: Severe sleep deprivation detected"))
    if health_data['heart_rate_variability'] < 30:
        alerts.append(("critical", "🚨 HIGH STRESS: Your body is under significant strain"))
    if health_data['screen_time_today_hours'] > 8:
        alerts.append(("warning", "⚠️ Screen time exceeding healthy limits"))
    if "hours ago" in health_data['last_meal']:
        hours = int(health_data['last_meal'].split()[0])
        if hours > 5:
            alerts.append(("warning", "⚠️ You haven't eaten in a while"))
    if health_data['water_intake_glasses'] < 3:
        alerts.append(("warning", "⚠️ Low water intake - stay hydrated"))
    if health_data['caffeine_drinks_today'] > 3:
        alerts.append(("warning", "⚠️ High caffeine - may affect sleep tonight"))
    return alerts

def get_ai_analysis(health_data, weekly_trends, user_question=None):
    system_prompt = """You are a caring Student Health & Productivity Assistant. 
    Analyze health data and give specific, actionable advice. Be concise but warm.
    Prioritize: 1) Urgent health concerns 2) Productivity warnings 3) Optimization tips
    Give SPECIFIC advice with times, not vague suggestions."""
    
    data_summary = f"""
    CURRENT: HR: {health_data['heart_rate']}bpm, HRV: {health_data['heart_rate_variability']}ms, 
    Sleep: {health_data['hours_slept_last_night']}hrs ({health_data['sleep_quality']}),
    Steps: {health_data['steps_today']}, Screen time: {health_data['screen_time_today_hours']}hrs,
    Water: {health_data['water_intake_glasses']} glasses, Caffeine: {health_data['caffeine_drinks_today']} drinks,
    Last meal: {health_data['last_meal']}, Time now: {health_data['current_time']}
    WEEKLY: Avg sleep: {weekly_trends['avg_sleep_hours']}hrs, Stress trend: {weekly_trends['stress_trend']},
    Best productivity: {weekly_trends['most_productive_time']}, Energy dips: {weekly_trends['energy_dips']}
    """
    
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": data_summary}
    ]
    
    if user_question:
        messages.append({"role": "user", "content": user_question})
    else:
        messages.append({"role": "user", "content": "Give a quick health check and what I should do right now."})
    
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=messages,
        max_tokens=500
    )
    return response.choices[0].message.content

# ============ MAIN UI ============

st.title("🎓 Student Health & Productivity Monitor")
st.caption("Powered by AI • Monitoring your wellbeing")

# Sidebar for data input (simulating Apple Watch)
with st.sidebar:
    st.header("📊 Your Health Data")
    st.caption("Simulating Apple Watch input")
    
    st.subheader("Vitals")
    st.session_state.heart_rate = st.slider("Heart Rate (bpm)", 50, 120, 85)
    st.session_state.hrv = st.slider("HRV - Stress (higher=better)", 10, 80, 35)
    st.session_state.sleep = st.slider("Hours Slept", 0.0, 12.0, 5.5, 0.5)
    
    st.subheader("Activity")
    st.session_state.steps = st.slider("Steps Today", 0, 15000, 2100)
    st.session_state.stand_hours = st.slider("Standing Hours", 0, 12, 3)
    st.session_state.screen_time = st.slider("Screen Time (hrs)", 0.0, 14.0, 7.5, 0.5)
    
    st.subheader("Nutrition")
    st.session_state.water = st.slider("Water (glasses)", 0, 12, 2)
    st.session_state.caffeine = st.slider("Caffeine drinks", 0, 8, 4)
    st.session_state.last_meal = st.selectbox("Last meal", ["1 hour ago", "3 hours ago", "6 hours ago", "8+ hours ago"])

# Get current data
health_data = get_student_health_data()
weekly_trends = get_weekly_trends()

# Main content area
col1, col2 = st.columns([2, 1])

with col1:
    # Alerts section
    alerts = check_alerts(health_data)
    if alerts:
        st.subheader("🚨 Alerts")
        for alert_type, alert_msg in alerts:
            if alert_type == "critical":
                st.error(alert_msg)
            else:
                st.warning(alert_msg)
    
    # AI Analysis
    st.subheader("🤖 AI Health Analysis")
    if st.button("🔍 Analyze My Status", type="primary"):
        with st.spinner("Analyzing your health data..."):
            analysis = get_ai_analysis(health_data, weekly_trends)
            st.session_state.last_analysis = analysis
    
    if "last_analysis" in st.session_state:
        st.info(st.session_state.last_analysis)
    
    # Chat interface
    st.subheader("💬 Ask Me Anything")
    user_question = st.text_input("e.g., 'Plan my evening' or 'When should I take a break?'")
    if user_question:
        with st.spinner("Thinking..."):
            response = get_ai_analysis(health_data, weekly_trends, user_question)
            st.success(response)

with col2:
    # Quick stats display
    st.subheader("📈 Current Stats")
    
    st.metric("❤️ Heart Rate", f"{health_data['heart_rate']} bpm")
    st.metric("😴 Sleep", f"{health_data['hours_slept_last_night']} hrs", 
              delta=f"{health_data['hours_slept_last_night'] - 7:.1f} from ideal")
    st.metric("👣 Steps", f"{health_data['steps_today']}", 
              delta=f"{health_data['steps_today'] - 8000} from goal")
    st.metric("📱 Screen Time", f"{health_data['screen_time_today_hours']} hrs")
    st.metric("💧 Water", f"{health_data['water_intake_glasses']}/8 glasses")
    
    # Today's schedule
    st.subheader("📅 Today")
    for event in health_data['calendar_events']:
        st.text(f"{event['time']} - {event['event']}")
    
    # Deadlines
    st.subheader("📝 Due Soon")
    for assignment in health_data['assignments_due']:
        st.text(f"• {assignment['name']}: {assignment['due']}")