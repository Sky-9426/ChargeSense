
import pandas as pd
import os

# Locate the project directory
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Load dataset
file_path = os.path.join(BASE_DIR, "datasets", "ChargingRecords.csv")
df = pd.read_csv(file_path)

print("\n========== EV DATA QUALITY ANALYSIS ==========")

# 1. Date range
df["StartDatetime"] = pd.to_datetime(
    df["StartDatetime"], errors="coerce"
)
df["EndDatetime"] = pd.to_datetime(
    df["EndDatetime"], errors="coerce"
)

print("\n1. DATE RANGE")
print("First session:", df["StartDatetime"].min())
print("Last session:", df["StartDatetime"].max())

# 2. Duration analysis
print("\n2. DURATION ANALYSIS")
print("Minimum duration:", df["Duration"].min())
print("Maximum duration:", df["Duration"].max())
print("Average duration:", round(df["Duration"].mean(), 2))
print("Negative duration records:", (df["Duration"] < 0).sum())
print("Zero duration records:", (df["Duration"] == 0).sum())

# Display negative duration records
print("\nRecords with negative duration:")
print(
    df[df["Duration"] < 0][
        ["ChargerID", "StartDatetime", "EndDatetime", "Duration", "Demand"]
    ].head(10).to_string(index=False)
)

# 3. Demand analysis
print("\n3. DEMAND ANALYSIS")
print("Minimum demand:", df["Demand"].min())
print("Maximum demand:", df["Demand"].max())
print("Average demand:", round(df["Demand"].mean(), 2))
print("Total recorded demand:", round(df["Demand"].sum(), 2))

# 4. Charger information
print("\n4. CHARGER INFORMATION")
print("Unique charger IDs:", df["ChargerID"].nunique())
print("Charger company values:")
print(df["ChargerCompany"].value_counts())
print("Charger type values:")
print(df["ChargerType"].value_counts())

# 5. Location information
print("\n5. LOCATION DISTRIBUTION")
print(df["Location"].value_counts())

# 6. Duplicate records
print("\n6. DUPLICATE RECORDS")
print("Duplicate rows:", df.duplicated().sum())

# 7. Compare duration with datetime difference
df["CalculatedDuration"] = (
    df["EndDatetime"] - df["StartDatetime"]
).dt.total_seconds() / 60

print("\n7. DATETIME AND DURATION COMPARISON")
print("Average datetime duration:",
      round(df["CalculatedDuration"].mean(), 2))

print("Records with different durations:",
      (df["CalculatedDuration"].round() != df["Duration"]).sum())

print("\n========== ANALYSIS COMPLETED ==========")
