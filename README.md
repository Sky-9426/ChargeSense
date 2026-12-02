# ⚡ IoT-Based EV Charging Demand Forecasting

An IoT-based EV Charging Demand Monitoring and Analytics System using Python, MQTT, Mosquitto, and Streamlit.

## 📌 Project Overview

This project analyzes historical Electric Vehicle (EV) charging transaction data using an IoT-based communication architecture.

Historical charging records are published through the MQTT protocol using a Python publisher. The Mosquitto MQTT broker transfers messages to a Python subscriber, which stores received records in a CSV file.

A Streamlit dashboard visualizes charging demand, session statistics, charger utilization, and location-based energy consumption.

**Note:** This implementation performs historical demand monitoring and analysis using dataset replay. It does not use machine learning or claim to predict future demand.

## 🎯 Objectives

- Analyze historical EV charging transactions.
- Implement MQTT-based data communication.
- Simulate charging-session data transmission.
- Monitor energy demand across charging locations.
- Compare fast and slow charging sessions.
- Visualize hourly and daily charging demand.
- Develop an interactive analytics dashboard.

## 🏗️ System Architecture

```text
Historical EV Charging Dataset
           |
           v
    Python Publisher
           |
           v
     MQTT Protocol
           |
           v
   Mosquitto Broker
           |
           v
    Python Subscriber
           |
           v
   Received CSV Records
           |
           v
    Streamlit Dashboard
           |
           v
   Interactive Analytics
```

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Application development |
| Pandas | Dataset processing |
| Paho-MQTT | MQTT communication |
| Mosquitto | MQTT message broker |
| Streamlit | Interactive dashboard |
| Plotly | Data visualization |
| CSV | Dataset and received data storage |

## 📊 Dataset Information

The project uses a historical EV charging transaction dataset containing 72,856 charging sessions.

Dataset fields include:

- UserID
- ChargerID
- ChargerCompany
- Location
- ChargerType
- StartDay
- StartTime
- EndDay
- EndTime
- StartDatetime
- EndDatetime
- Duration
- Demand

The original dataset is not included in this repository. Place the downloaded `ChargingRecords.csv` file inside the `datasets/` folder before running the application.

## 🖥️ Dashboard Preview

The ChargeSense dashboard provides live updates as historical charging sessions are replayed through MQTT. The dashboard reports observed data and analytics; it does not generate future predictions.

### 1. Dashboard overview

![ChargeSense dashboard overview](screenshots/01-dashboard-overview.png)

### 2. Daily demand trend and fast-charger share

![Daily demand trend](screenshots/02-demand-trend.png)

### 3. Demand by location and charger type

![Location demand analysis](screenshots/03-location-analysis.png)

### 4. Charging time patterns

![Hourly and weekday charging patterns](screenshots/04-time-patterns.png)

### 5. Charger and company analysis

![Charger and company analysis](screenshots/05-chargers-companies.png)

### 6. Session duration and energy relationship

![Session duration analysis](screenshots/06-session-duration.png)

### 7. Latest charging sessions

![Latest charging sessions](screenshots/07-latest-sessions.png)

### 8. Data quality monitoring

![Data quality metrics](screenshots/08-data-quality.png)

## ✨ Dashboard Features

- Total charging sessions
- Total energy demand (kWh)
- Average energy per session
- Average charging duration
- Unique charging stations
- Energy demand by location
- Hourly energy demand analysis
- Daily energy demand trends
- Fast vs. slow charger comparison
- Top chargers by energy demand
- Latest 15 charging sessions
- Data quality monitoring
- Interactive filters for location, charger type, company, hour, and date
- CSV export
- Automatic dashboard refresh

## 📁 Project Structure

```text
EV_Charging_Demand_Forecasting/
│
├── dashboard/
│   └── app.py
│
├── screenshots/
│   ├── 01-dashboard-overview.png
│   ├── 02-demand-trend.png
│   ├── 03-location-analysis.png
│   ├── 04-time-patterns.png
│   ├── 05-chargers-companies.png
│   ├── 06-session-duration.png
│   ├── 07-latest-sessions.png
│   └── 08-data-quality.png
│
├── src/
│   ├── mqtt_publisher.py
│   ├── mqtt_subscriber.py
│   ├── inspect_dataset.py
│   ├── analyze_dataset.py
│   ├── verify_timestamps.py
│   └── investigate_duration.py
│
├── datasets/                  # local dataset; not committed
├── results/                   # generated received data; not committed
│
├── .streamlit/
│   └── config.toml
│
├── .gitignore
├── requirements.txt
└── README.md
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/Sky-9426/EV_Charging_Demand_Forecasting.git
cd EV_Charging_Demand_Forecasting
```

### 2. Install Python dependencies

```bash
python -m pip install -r requirements.txt
```

### 3. Install and start Mosquitto

Install the Mosquitto MQTT broker and ensure its service is running.

### 4. Add the dataset

Place `ChargingRecords.csv` inside:

```text
datasets/ChargingRecords.csv
```

### 5. Start the MQTT Subscriber

Open the first terminal:

```bash
python src/mqtt_subscriber.py
```

### 6. Start the MQTT Publisher

Open the second terminal:

```bash
python src/mqtt_publisher.py
```

The publisher reads the historical dataset, sorts valid records chronologically, and publishes charging sessions to:

```text
ev/charging/session
```

The subscriber receives the messages and saves them into:

```text
results/received_sessions.csv
```

### 7. Launch the Streamlit Dashboard

Open the third terminal:

```bash
python -m streamlit run dashboard/app.py
```

Open the local dashboard:

```text
http://localhost:8501
```

## 🔄 Data Flow

1. Historical charging records are loaded from the CSV dataset.
2. Python publisher converts each session into JSON.
3. MQTT messages are sent to the Mosquitto broker.
4. Python subscriber receives the messages.
5. Received records are stored in CSV format.
6. Streamlit reads the received records.
7. Plotly generates interactive analytics.
8. Dashboard refreshes periodically as new records arrive.

## 🔮 Future Enhancements

- Integration with real EV charging stations.
- Live energy monitoring.
- EV charging load forecasting.
- Peak-demand analysis and alerts.
- Cloud-based MQTT communication.
- Smart charging optimization.

## 👩‍💻 Author

**J SRI SAI MAHESH**

Electronics and Communication Engineering

B.V. Raju Institute of Technology

## 📄 License

This project is intended for educational and academic purposes.
