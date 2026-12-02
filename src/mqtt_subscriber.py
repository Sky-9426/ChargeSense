
import os
import json
import csv
import paho.mqtt.client as mqtt

# ==========================================
# 1. PROJECT CONFIGURATION
# ==========================================

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

RESULTS_DIR = os.path.join(BASE_DIR, "results")
CSV_FILE = os.path.join(RESULTS_DIR, "received_sessions.csv")

os.makedirs(RESULTS_DIR, exist_ok=True)

# ==========================================
# 2. MQTT CONFIGURATION
# ==========================================

BROKER = "localhost"
PORT = 1883
TOPIC = "ev/charging/session"

# CSV columns
CSV_COLUMNS = [
    "UserID",
    "ChargerID",
    "ChargerCompany",
    "Location",
    "ChargerType",
    "StartDatetime",
    "EndDay",
    "EndTime",
    "Duration",
    "Demand",
    "data_source"
]

# ==========================================
# 3. SAVE MESSAGE TO CSV
# ==========================================

def save_to_csv(record):

    file_exists = os.path.exists(CSV_FILE)

    with open(CSV_FILE, mode="a", newline="", encoding="utf-8") as file:

        writer = csv.DictWriter(file, fieldnames=CSV_COLUMNS)

        # Write column headings for a new file
        if not file_exists or os.path.getsize(CSV_FILE) == 0:
            writer.writeheader()

        writer.writerow(record)

# ==========================================
# 4. MQTT CALLBACK FUNCTIONS
# ==========================================

def on_connect(client, userdata, flags, reason_code, properties):

    if reason_code == 0:
        print("\nConnected to Mosquitto MQTT Broker!")
        client.subscribe(TOPIC)
        print("Subscribed to topic:", TOPIC)
        print("\nWaiting for EV charging session data...\n")

    else:
        print("MQTT connection failed:", reason_code)


def on_message(client, userdata, message):

    try:
        payload = message.payload.decode("utf-8")

        record = json.loads(payload)

        # Save received record to CSV
        save_to_csv(record)

        print("-----------------------------------")
        print("EV CHARGING SESSION RECEIVED")
        print("-----------------------------------")
        print("Charger ID:", record["ChargerID"])
        print("Location:", record["Location"])
        print("Demand:", record["Demand"], "kWh")
        print("Saved to CSV:", CSV_FILE)
        print()

    except Exception as error:
        print("Error processing MQTT message:", error)

# ==========================================
# 5. CREATE MQTT SUBSCRIBER
# ==========================================

client = mqtt.Client(
    callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
    client_id="ev_charging_subscriber"
)

client.on_connect = on_connect
client.on_message = on_message

# ==========================================
# 6. CONNECT AND LISTEN
# ==========================================

print("Connecting to MQTT broker...")

client.connect(BROKER, PORT, 60)

print("Starting EV charging data subscriber...")

client.loop_forever()
