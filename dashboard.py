import streamlit as st
import pandas as pd
import plotly.express as px
import os
from datetime import datetime

# ------------------------------------------------
# CONFIG
# ------------------------------------------------
st.set_page_config(page_title="Carbon-Aware Storage Engine v3.0", layout="wide")

CSV_FILE = "carbon_data.csv"
CARBON_BUDGET = 50000.0

st.title("🌱 Carbon-Aware Cloud Storage Optimization")

# ------------------------------------------------
# LOAD DATA SAFELY
# ------------------------------------------------
if not os.path.exists(CSV_FILE):
    st.warning("⚠ Please run src/main.py first.")
    st.stop()

df = pd.read_csv(CSV_FILE)

df["Timestamp"] = pd.to_datetime(df["Timestamp"], format="mixed", errors="coerce")
df["Intensity"] = pd.to_numeric(df["Intensity"], errors="coerce")
df["Waste_Score"] = pd.to_numeric(df["Waste_Score"], errors="coerce")

df = df.dropna()

if df.empty:
    st.error("No valid data available.")
    st.stop()

# ------------------------------------------------
# DYNAMIC CLASSIFICATION (Balanced)
# ------------------------------------------------
low_threshold = df["Intensity"].quantile(0.33)
high_threshold = df["Intensity"].quantile(0.66)

def classify(intensity):
    if intensity <= low_threshold:
        return "Clean"
    elif intensity <= high_threshold:
        return "Moderate"
    else:
        return "Dirty"

df["Status"] = df["Intensity"].apply(classify)

latest = df.sort_values("Timestamp").iloc[-1]
current_intensity = float(latest["Intensity"])
current_status = classify(current_intensity)
total_waste = df["Waste_Score"].sum()

# ------------------------------------------------
# SIDEBAR
# ------------------------------------------------
st.sidebar.title("🛡 Engine Status")
st.sidebar.toggle("System Active", value=True)
st.sidebar.metric("Cumulative Carbon Debt", f"{total_waste:.2f} g")
st.sidebar.caption("v3.0 Adaptive Intelligence Edition")

# ============================================================
# 1️⃣ DECISION ENGINE
# ============================================================
st.header("🌱 Carbon-Aware Storage Decision Engine")

if current_status == "Dirty":
    st.error(f"🚨 GRID STATUS: DIRTY ({current_intensity:.1f} g/kWh)")
elif current_status == "Moderate":
    st.warning(f"⚠ GRID STATUS: MODERATE ({current_intensity:.1f} g/kWh)")
else:
    st.success(f"✅ GRID STATUS: CLEAN ({current_intensity:.1f} g/kWh)")

col1, col2 = st.columns(2)
col1.metric("Current Intensity", f"{current_intensity:.1f} g/kWh")
col2.metric("Dynamic Classification", current_status)

# ============================================================
# 2️⃣ SCHEDULER
# ============================================================
st.divider()
st.header("💡 Carbon-Aware Scheduler")

if current_status == "Dirty":
    st.warning("⏳ Recommendation: Delay heavy workload.")
elif current_status == "Moderate":
    st.info("⚖ Consider partial workload execution.")
else:
    st.success("⚡ Safe to execute workload.")

# ============================================================
# 3️⃣ TIMELINE + REGIONAL WASTE
# ============================================================
st.divider()
colA, colB = st.columns(2)

with colA:
    st.subheader("📈 Intensity Timeline")
    fig_line = px.line(df, x="Timestamp", y="Intensity", color="Zone")
    st.plotly_chart(fig_line, use_container_width=True)

with colB:
    st.subheader("🍕 Regional Waste Distribution")
    waste_dist = df.groupby("Zone")["Waste_Score"].sum().reset_index()
    fig_pie = px.pie(waste_dist, values="Waste_Score", names="Zone")
    st.plotly_chart(fig_pie, use_container_width=True)

# ============================================================
# 4️⃣ SUSTAINABILITY SCORECARD
# ============================================================
st.divider()
st.header("🌍 Sustainability Scorecard")

annual_projection = (total_waste / 1000) * 365
carbon_tax_saved = total_waste * 0.000042
tree_equivalent = total_waste / 2

c1, c2, c3 = st.columns(3)
c1.metric("Projected Annual Offset", f"{annual_projection:.2f} kg CO₂")
c2.metric("Carbon Tax Avoidance", f"${carbon_tax_saved:.2f}")
c3.metric("Tree Absorption Equivalent", f"{tree_equivalent:.1f} hrs")

# ============================================================
# 5️⃣ CERTIFICATION
# ============================================================
st.divider()
st.header("🏆 Sustainability Certification")

rank = "CARBON GUARDIAN"
st.info(f"RANK: {rank}")

progress = min(1.0, total_waste / CARBON_BUDGET)
st.progress(progress)
st.write(f"{total_waste:.0f} g / {CARBON_BUDGET:.0f} g toward Net-Zero")

# ============================================================
# 6️⃣ GLOBAL PULSE
# ============================================================
st.divider()
st.header("🌍 Global Pulse")

zone_map = {"DE": "DEU", "PL": "POL"}
df["ISO"] = df["Zone"].map(zone_map)

latest_zone = df.sort_values("Timestamp").groupby("Zone").tail(1)

fig_map = px.scatter_geo(
    latest_zone,
    locations="ISO",
    size="Intensity",
    color="Status",
    color_discrete_map={
        "Clean": "green",
        "Moderate": "orange",
        "Dirty": "red"
    },
    projection="natural earth"
)

st.plotly_chart(fig_map, use_container_width=True)

# ============================================================
# 7️⃣ 24-HOUR OUTLOOK (Balanced Automatically)
# ============================================================
st.divider()
st.header("🕒 24-Hour Energy Outlook")

df["Hour"] = df["Timestamp"].dt.hour
hourly = df.groupby("Hour")["Intensity"].mean().reset_index()

hourly["Status"] = hourly["Intensity"].apply(classify)

fig_bar = px.bar(
    hourly,
    x="Hour",
    y="Intensity",
    color="Status",
    color_discrete_map={
        "Clean": "green",
        "Moderate": "orange",
        "Dirty": "red"
    }
)

st.plotly_chart(fig_bar, use_container_width=True)

# ============================================================
# 8️⃣ GRID INTELLIGENCE
# ============================================================
st.divider()
st.header("⚡ Grid Intelligence & Roadmap")

colX, colY = st.columns(2)

with colX:
    mix_df = pd.DataFrame({
        "Source": ["Coal", "Gas", "Solar/Wind", "Nuclear"],
        "Share": [45, 20, 25, 10]
    })
    fig_mix = px.pie(mix_df, values="Share", names="Source", hole=0.4)
    st.plotly_chart(fig_mix, use_container_width=True)

with colY:
    st.progress(progress)
    st.write("Net-Zero Progress")

# ============================================================
# 9️⃣ POLICY CONTROLLER
# ============================================================
st.divider()
st.header("🤖 Autonomous Policy Controller")

carbon_lock = st.toggle("Enable Carbon-Lock (Auto-Pilot)")
strictness = st.slider("Strictness", 0, 100, 50)

# ============================================================
# 🔟 OPERATIONAL SIMULATOR
# ============================================================
st.divider()
st.header("🚀 Operational Simulator")

task = st.selectbox("Storage Task",
                    ["Database Archive", "Local Backup", "Cloud Sync"])

if st.button("Attempt Execution"):

    decision = "EXECUTED"
    if current_status == "Dirty":
        decision = "BLOCKED"

    sim_df = pd.DataFrame({
        "Time": [datetime.now().strftime("%H:%M:%S")],
        "Task": [task],
        "Decision": [decision],
        "Grid Status": [current_status]
    })

    st.dataframe(sim_df, use_container_width=True)

# ============================================================
# 1️⃣1️⃣ RAW AUDIT LOGS (LAST)
# ============================================================
st.divider()
st.header("📋 View Raw Audit Logs")

st.dataframe(
    df.sort_values("Timestamp", ascending=False),
    use_container_width=True
)