
import streamlit as st
import time
import random
import pandas as pd
import plotly.express as px
import folium
from streamlit_folium import st_folium
from fpdf import FPDF
import json
import pyttsx3

# ---------------------- CONFIG ----------------------
st.set_page_config(page_title="🌐 AI Satellite Agent Network Dashboard",  page_icon="🛰️" , layout="wide")
st.markdown(
    "<h1 class='custom-title'>🌐 Ultra-Advanced 🛰️ AI Satellite Internet Agent Network Monitoring Dashboard</h1>",
    unsafe_allow_html=True
)

# ---------------------- CUSTOM CSS ----------------------
st.markdown("""
    <style>
    /* Google Font Import */
    @import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@600&family=Poppins:wght@400;600&display=swap');

    /* Background Gradient */
    .stApp {
        background: linear-gradient(135deg, #0f2027, #203a43, #2c5364);
        color: #ffffff;
        font-family: 'Poppins', sans-serif;
    }

    /* Title Styling */
    .custom-title {
        font-family: 'Orbitron', sans-serif;
        font-size: 40px;
        font-weight: 600;
        text-align: center;
        padding: 20px;
        background: linear-gradient(90deg, #00c6ff, #0072ff);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }

    /* Subheader Styling */
    h2, h3, h4 {
        font-family: 'Poppins', sans-serif;
        color: #00c6ff !important;
    }

    /* Button Styling */
    div.stButton > button {
        background: linear-gradient(90deg, #0072ff, #00c6ff);
        color: white;
        border-radius: 10px;
        border: none;
        font-size: 16px;
        font-weight: 600;
        padding: 10px 24px;
        transition: 0.3s;
        font-family: 'Poppins', sans-serif;
    }
    div.stButton > button:hover {
        background: linear-gradient(90deg, #00c6ff, #0072ff);
        transform: scale(1.05);
    }

    /* Dataframe Styling */
    .dataframe {
        background-color: #1e2a38;
        color: white;
    }
    </style>
""", unsafe_allow_html=True)

# ---------------------- STATE INIT ----------------------
if "connections" not in st.session_state:
    st.session_state.connections = []
if "logs" not in st.session_state:
    st.session_state.logs = []
if "alerts" not in st.session_state:
    st.session_state.alerts = []
if "voice_alerts" not in st.session_state:
    st.session_state.voice_alerts = False
if "auto_refresh" not in st.session_state:
    st.session_state.auto_refresh = False

# ---------------------- FUNCTIONS ----------------------
def simulate_connection():
    countries = {
        "US": [37.0902, -95.7129],
        "UK": [55.3781, -3.4360],
        "DE": [51.1657, 10.4515],
        "IN": [20.5937, 78.9629],
        "PK": [30.3753, 69.3451],
        "CN": [35.8617, 104.1954],
        "FR": [46.6034, 1.8883],
        "CA": [56.1304, -106.3468],
        "BR": [-14.2350, -51.9253],
        "JP": [36.2048, 138.2529]
    }
    country = random.choice(list(countries.keys()))
    coords = countries[country]
    latency = random.randint(20, 300)
    packet_loss = random.choice([0, 0, 1, 2, 5])
    status = "✅ Active" if latency < 150 else "⚠️ Waiting" if latency < 250 else "❌ Failed"
    return {
        "IP": f"192.168.{random.randint(0,255)}.{random.randint(1,255)}",
        "Country": country,
        "Latency(ms)": latency,
        "Packet Loss(%)": packet_loss,
        "Status": status,
        "Host": f"host{random.randint(100,999)}.example.com",
        "ISP": random.choice(["Comcast", "AT&T", "PTCL", "Jio", "China Telecom", "Orange", "NTT"]),
        "Lat": coords[0] + random.uniform(-2, 2),
        "Lon": coords[1] + random.uniform(-2, 2),
        "Time": time.strftime("%H:%M:%S")
    }

def ai_diagnosis(df):
    if df.empty:
        return "No data available for analysis."
    risky = df[(df["Latency(ms)"] > 200) | (df["Packet Loss(%)"] > 2)]
    if risky.empty:
        return "✅ All connections are stable."
    else:
        suggestion = "Consider rerouting traffic via alternative nodes."
        if risky["Packet Loss(%)"].max() > 4:
            suggestion = "High packet loss detected. Possible DDoS — consider blocking."
        return f"⚠️ {len(risky)} unstable connections detected. {suggestion}"

def security_check(ip, isp):
    # Mock security: suspicious ISPs/countries
    bad_isps = ["China Telecom", "UnknownISP"]
    if ip.endswith("0") or ip.endswith("5") or isp in bad_isps:
        return "🚨 Suspicious activity flagged (Mock)"
    return "✅ Clean"

def export_pdf(df):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    pdf.cell(200, 10, "Network Report", ln=True, align="C")
    for _, row in df.iterrows():
        pdf.cell(200, 10, f"{row['Time']} - {row['IP']} ({row['Country']}) | Latency: {row['Latency(ms)']} | Loss: {row['Packet Loss(%)']} | {row['Status']}", ln=True)
    filename = "network_report.pdf"
    pdf.output(filename)
    return filename

def voice_alert(message):
    if st.session_state.voice_alerts:
        engine = pyttsx3.init()
        engine.say(message)
        engine.runAndWait()

def performance_score(latency, loss):
    score = 100 - (latency / 3 + loss * 10)
    return max(0, min(100, score))

# ---------------------- CONTROLS ----------------------
col1, col2, col3, col4, col5 = st.columns([1,1,1,1,1])
with col1:
    if st.button("➕ Add Connection"):
        conn = simulate_connection()
        st.session_state.connections.append(conn)
        st.session_state.logs.append(conn)
        if conn["Status"] != "✅ Active":
            st.session_state.alerts.append(conn)
            voice_alert(f"Warning! Connection {conn['IP']} is unstable")
        st.rerun()
with col2:
    if st.button("📤 Export Report"):
        if st.session_state.connections:
            file = export_pdf(pd.DataFrame(st.session_state.connections))
            st.success(f"Report exported: {file}")
        else:
            st.warning("No data to export!")
with col3:
    if st.button("🔄 Manual Refresh"):
        conn = simulate_connection()
        st.session_state.connections.append(conn)
        st.session_state.logs.append(conn)
        st.rerun()
with col4:
    st.session_state.voice_alerts = st.toggle("🎙️ Voice Alerts", value=st.session_state.voice_alerts)
with col5:
    st.session_state.auto_refresh = st.toggle("⚡ Auto Refresh (5s)", value=st.session_state.auto_refresh)

if st.session_state.auto_refresh:
    conn = simulate_connection()
    st.session_state.connections.append(conn)
    st.session_state.logs.append(conn)
    time.sleep(5)
    st.rerun()

# ---------------------- FILTER ----------------------
st.sidebar.header("🔍 Filters")
country_filter = st.sidebar.multiselect("Filter by Country", options=list(set([c["Country"] for c in st.session_state.connections])), default=None)
status_filter = st.sidebar.multiselect("Filter by Status", options=["✅ Active", "⚠️ Waiting", "❌ Failed"], default=None)

df = pd.DataFrame(st.session_state.connections)
if not df.empty:
    if country_filter:
        df = df[df["Country"].isin(country_filter)]
    if status_filter:
        df = df[df["Status"].isin(status_filter)]

# ---------------------- DATAFRAME ----------------------
st.subheader("📋 Live Connections")
if not df.empty:
    df["PerfScore"] = df.apply(lambda x: performance_score(x["Latency(ms)"], x["Packet Loss(%)"]), axis=1)
    st.dataframe(df, use_container_width=True)
else:
    st.info("No connections yet.")

# ---------------------- WORLD MAP ----------------------
st.subheader("🗺️ Live World Map")
if not df.empty:
    m = folium.Map(location=[20,0], zoom_start=2)
    for _, row in df.iterrows():
        popup = f"""
        <b>IP:</b> {row['IP']}<br>
        <b>Host:</b> {row['Host']}<br>
        <b>Country:</b> {row['Country']}<br>
        <b>Status:</b> {row['Status']}<br>
        <b>ISP:</b> {row['ISP']}<br>
        <b>PerfScore:</b> {row['PerfScore']}
        """
        folium.Marker([row['Lat'], row['Lon']],
                      popup=popup,
                      tooltip=row['Country'],
                      icon=folium.Icon(color="green" if "Active" in row["Status"] else "red")).add_to(m)
    st_folium(m, width=900, height=500)

# ---------------------- HEATMAP ----------------------
st.subheader("🌍 Country Heatmap (Connections Density)")
if not df.empty:
    country_counts = df["Country"].value_counts().reset_index()
    country_counts.columns = ["Country", "Connections"]
    fig_heat = px.choropleth(country_counts,
                             locations="Country",
                             locationmode="country names",
                             color="Connections",
                             color_continuous_scale="Reds",
                             title="Connections Density by Country")
    st.plotly_chart(fig_heat, use_container_width=True)

# ---------------------- PERFORMANCE & TRENDS ----------------------
st.subheader("📡 Network Trends")
if not df.empty:
    fig_latency = px.line(df, x="Time", y="Latency(ms)", color="Country", markers=True, title="Latency Over Time")
    fig_loss = px.bar(df, x="Country", y="Packet Loss(%)", color="Packet Loss(%)", title="Packet Loss by Country")
    fig_score = px.area(df, x="Time", y="PerfScore", color="Country", title="Performance Score Over Time")

    st.plotly_chart(fig_latency, use_container_width=True)
    st.plotly_chart(fig_loss, use_container_width=True)
    st.plotly_chart(fig_score, use_container_width=True)

# ---------------------- SMART ALERTS ----------------------
st.subheader("🔔 Smart Alerts")
if not df.empty:
    alerts = df[(df["Latency(ms)"] > 150) | (df["Packet Loss(%)"] > 2)]
    if not alerts.empty:
        st.error(f"🚨 {len(alerts)} high risk connections detected!")
        for _, row in alerts.iterrows():
            st.write(f"❌ {row['IP']} | {row['Country']} | Latency {row['Latency(ms)']} ms | Loss {row['Packet Loss(%)']}%")
    else:
        st.success("✅ All connections are within safe limits.")

# ---------------------- SECURITY CHECK ----------------------
st.subheader("🛡️ Security Check")
if not df.empty:
    for _, row in df.iterrows():
        st.write(f"{row['IP']} ({row['ISP']}) → {security_check(row['IP'], row['ISP'])}")

# ---------------------- AI ANALYSIS ----------------------
st.subheader("🧠 AI Diagnosis")
st.info(ai_diagnosis(df))

# ---------------------- LEADERBOARD ----------------------
st.subheader("🏆 Top Countries by Failures")
if not df.empty:
    failures = df[df["Status"] == "❌ Failed"]["Country"].value_counts().reset_index()
    failures.columns = ["Country", "Failures"]
    if not failures.empty:
        st.bar_chart(failures.set_index("Country"))
    else:
        st.info("No failed connections yet.")

# ---------------------- ALERT HISTORY ----------------------
st.subheader("📜 Alert History")
if st.session_state.alerts:
    st.table(pd.DataFrame(st.session_state.alerts))
else:
    st.info("No alerts yet.")

# ---------------------- LOGS ----------------------
st.subheader("🗂️ Logs")
if st.session_state.logs:
    log_df = pd.DataFrame(st.session_state.logs)
    st.dataframe(log_df)
    st.download_button("⬇️ Download Logs JSON", json.dumps(st.session_state.logs, indent=2), "logs.json")
    st.download_button("⬇️ Download Logs CSV", log_df.to_csv(index=False), "logs.csv")

    # 🚨 New Delete Logs Feature
    if st.button("🗑️ Delete All Logs"):
        st.session_state.logs.clear()
        st.session_state.connections.clear()
        st.session_state.alerts.clear()
        st.success("✅ All logs, alerts, and connections have been deleted!")
        st.rerun()
else:
    st.info("No logs yet.")


