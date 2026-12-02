
import pandas as pd
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
file_path = os.path.join(BASE_DIR, "datasets", "ChargingRecords.csv")

df = pd.read_csv(file_path)

# Reconstruct timestamps using date and time columns
df["ActualStart"] = pd.to_datetime(
    df["StartDay"] + " " + df["StartTime"],
    errors="coerce"
)

df["ActualEnd"] = pd.to_datetime(
    df["EndDay"] + " " + df["EndTime"],
    errors="coerce"
)

# Calculate connection duration in minutes
df["CalculatedDuration"] = (
    df["ActualEnd"] - df["ActualStart"]
).dt.total_seconds() / 60

# Compare with the dataset duration
df["DurationDifference"] = (
    df["CalculatedDuration"] - df["Duration"]
)

print("\n========== TIMESTAMP VERIFICATION ==========")

print("\nTotal records:", len(df))

print("\nInvalid start timestamps:",
      df["ActualStart"].isna().sum())

print("Invalid end timestamps:",
      df["ActualEnd"].isna().sum())

print("\nCalculated duration statistics:")
print(df["CalculatedDuration"].describe())

print("\nDuration differences:")
print(df["DurationDifference"].describe())

print("\nExact duration matches:",
      (df["DurationDifference"].abs() < 0.01).sum())

print("\nDuration mismatches:",
      (df["DurationDifference"].abs() >= 0.01).sum())

print("\nSample mismatched records:")

mismatch = df[df["DurationDifference"].abs() >= 0.01]

print(
    mismatch[
        [
            "StartDay",
            "StartTime",
            "EndDay",
            "EndTime",
            "Duration",
            "CalculatedDuration",
            "DurationDifference"
        ]
    ].head(10).to_string(index=False)
)

print("\n========== VERIFICATION COMPLETED ==========")
