import requests
import os
import time
import csv
from datetime import datetime
from dotenv import load_dotenv

# ------------------------------------------------
# LOAD TOKEN
# ------------------------------------------------
load_dotenv()
AUTH_TOKEN = os.getenv("ELECTRICITY_MAPS_TOKEN")

if not AUTH_TOKEN:
    print("❌ API Token not found in .env file")
    exit()

# ------------------------------------------------
# CONFIGURATION (Balanced & Realistic)
# ------------------------------------------------
REGIONS = ["FR", "NO", "SE", "ES"]
THRESHOLD = 200                 # Realistic green limit (not 30!)
STORAGE_LOAD_KWH = 0.05         # Simulated storage workload
CARBON_BUDGET = 50000.0         # Budget
CSV_LOG = "carbon_data.csv"

# ------------------------------------------------
# HELPER: Get total waste
# ------------------------------------------------
def get_total_waste():
    if not os.path.exists(CSV_LOG):
        return 0.0

    try:
        total = 0.0
        with open(CSV_LOG, "r") as f:
            reader = csv.DictReader(f)
            for row in reader:
                total += float(row["Waste_Score"])
        return total
    except:
        return 0.0


# ------------------------------------------------
# LOG EVENT
# ------------------------------------------------
def log_event(zone, intensity, status, waste):
    file_exists = os.path.isfile(CSV_LOG)

    with open(CSV_LOG, "a", newline="") as f:
        writer = csv.writer(f)

        if not file_exists:
            writer.writerow([
                "Timestamp",
                "Zone",
                "Intensity",
                "Status",
                "Waste_Score"
            ])

        writer.writerow([
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            zone,
            round(intensity, 2),
            status,
            round(waste, 3)
        ])


# ------------------------------------------------
# MAIN AUDIT FUNCTION
# ------------------------------------------------
def run_audit():

    print("\n🔎 Running Carbon Audit...")

    total_waste = get_total_waste()
    budget_left = max(0, CARBON_BUDGET - total_waste)

    print(f"📊 Total Waste: {total_waste:.2f} g")
    print(f"💰 Budget Remaining: {budget_left:.2f} g")

    for zone in REGIONS:
        try:
            url = f"https://api.electricitymaps.com/v3/carbon-intensity/latest?zone={zone}"
            response = requests.get(
                url,
                headers={"auth-token": AUTH_TOKEN},
                timeout=10
            )

            if response.status_code == 200:

                data = response.json()
                intensity = float(data["carbonIntensity"])

                # ------------------------------------------------
                # REALISTIC WASTE MODEL
                # ------------------------------------------------
                waste = max(0, (intensity - THRESHOLD) * STORAGE_LOAD_KWH)

                status = "DIRTY" if intensity > THRESHOLD else "CLEAN"

                print(f"📍 {zone} → {intensity:.1f} g/kWh | {status}")
                print(f"   Waste Added: {waste:.2f} g")

                log_event(zone, intensity, status, waste)

            else:
                print(f"⚠ API Error for {zone}: {response.status_code}")

        except Exception as e:
            print(f"❌ Error fetching data for {zone}: {e}")


# ------------------------------------------------
# LOOP
# ------------------------------------------------
try:
    while True:
        run_audit()
        time.sleep(60)   # runs every 1 minute

except KeyboardInterrupt:
    print("\n🛑 Monitoring Stopped.")