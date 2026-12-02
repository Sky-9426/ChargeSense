
import pandas as pd
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
file_path = os.path.join(BASE_DIR, "datasets", "ChargingRecords.csv")

df = pd.read_csv(file_path)

# Reconstruct complete timestamps
df["ActualStart"] = pd.to_datetime(
    df["StartDay"] + " " + df["StartTime"]
)

df["ActualEnd"] = pd.to_datetime(
    df["EndDay"] + " " + df["EndTime"]
)

# Calculate duration from timestamps
df["CalculatedDuration"] = (
    df["ActualEnd"] - df["ActualStart"]
).dt.total_seconds() / 60

# Calculate difference
df["Difference"] = (
    df["CalculatedDuration"] - df["Duration"]
)

print("\n========== DURATION INVESTIGATION ==========")

# Count discrepancies at different levels
for limit in [0.5, 1, 5, 60]:
    count = (df["Difference"].abs() > limit).sum()
    print(f"Records differing by more than {limit} minutes: {count}")

# Show 15 largest discrepancies
print("\nLARGEST DURATION DISCREPANCIES:")

columns = [
    "ChargerID",
    "StartDay",
    "StartTime",
    "EndDay",
    "EndTime",
    "Duration",
    "CalculatedDuration",
    "Difference"
]

largest = df.loc[
    df["Difference"].abs().nlargest(15).index,
    columns
]

print(largest.to_string(index=False))

# Check negative calculated durations
print("\nNEGATIVE CALCULATED DURATIONS:")
print((df["CalculatedDuration"] < 0).sum())

print("\n========== INVESTIGATION COMPLETED ==========")
