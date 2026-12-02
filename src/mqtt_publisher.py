
import os
import json
import time
import pandas as pd
import paho.mqtt.client as mqtt

# ==========================================
# 1. PROJECT CONFIGURATION
# ==========================================

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DATASET_PATH = os.path.join(
    BASE_DIR, "datasets", "ChargingRecords.csv"
)

# ==========================================
# 2. MQTT CONFIGURATION
# ==========================================

BROKER = "localhost"
PORT = 1883
TOPIC = "ev/charging/session"

# Delay between records (seconds)
PUBLISH_DELAY = 0.1

# ==========================================
# 3. LOAD COMPLETE DATASET
# ==========================================

print("Loading complete EV charging dataset...")

df = pd.read_csv(DATASET_PATH)

print("Total records loaded:", len(df))

# Create complete session start timestamp
df["SessionStart"] = pd.to_datetime(
    df["StartDay"].astype(str) + " " + df["StartTime"].astype(str),
    errors="coerce"
)

# Remove invalid start timestamps
df = df.dropna(subset=["SessionStart"])

# Sort records chronologically
df = df.sort_values("SessionStart").reset_index(drop=True)

total_records = len(df)

print("Valid records to publish:", total_records)

# ==========================================
# 4. CREATE MQTT PUBLISHER
# ==========================================

client = mqtt.Client(
    callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
    client_id="ev_charging_publisher"
)

print("\nConnecting to MQTT broker...")

client.connect(BROKER, PORT, 60)
client.loop_start()

# Wait for connection
for attempt in range(20):
    if client.is_connected():
        break
    time.sleep(0.25)

if not client.is_connected():
    print("ERROR: MQTT connection failed.")
    client.loop_stop()
    raise SystemExit

print("Connected to MQTT broker!")

# ==========================================
# 5. PUBLISH ALL DATASET RECORDS
# ==========================================

print("\nStarting complete dataset replay...\n")

try:
    for index, row in df.iterrows():

        record = {
            "UserID": int(row["UserID"]),
            "ChargerID": int(row["ChargerID"]),
            "ChargerCompany": int(row["ChargerCompany"]),
            "Location": str(row["Location"]),
            "ChargerType": int(row["ChargerType"]),
            "StartDatetime": str(row["SessionStart"]),
            "EndDay": str(row["EndDay"]),
            "EndTime": str(row["EndTime"]),
            "Duration": int(row["Duration"]),
            "Demand": float(row["Demand"]),
            "data_source": "historical_dataset_replay"
        }

        message = json.dumps(record)

        result = client.publish(TOPIC, message, qos=1)
        result.wait_for_publish()

        if result.rc != mqtt.MQTT_ERR_SUCCESS:
            print("Publishing failed at record:", index + 1)
            continue

        # Display progress every 1000 records
        if (index + 1) % 1000 == 0:
            print(
                f"Published {index + 1}/{total_records} records"
            )

        time.sleep(PUBLISH_DELAY)

except KeyboardInterrupt:
    print("\nPublishing interrupted by user.")

finally:
    client.loop_stop()
    client.disconnect()
    print("\nMQTT publisher disconnected.")

print("Dataset replay process finished.")
