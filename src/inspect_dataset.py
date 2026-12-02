
import pandas as pd
import os

# Get the main project directory
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Dataset location
file_path = os.path.join(BASE_DIR, "datasets", "ChargingRecords.csv")

# Check whether the dataset exists
if not os.path.exists(file_path):
    print("ERROR: Dataset file not found!")
    print("Expected location:", file_path)
    raise SystemExit

# Load the dataset
df = pd.read_csv(file_path)

print("\n========================================")
print("       EV CHARGING DATASET ANALYSIS")
print("========================================")

# Dataset dimensions
print("\n1. DATASET SHAPE")
print("Total Records:", df.shape[0])
print("Total Columns:", df.shape[1])

# Column names
print("\n2. COLUMN NAMES")
for column in df.columns:
    print("-", column)

# Data types
print("\n3. DATA TYPES")
print(df.dtypes)

# First 10 records
print("\n4. FIRST 10 RECORDS")
print(df.head(10).to_string(index=False))

# Missing values
print("\n5. MISSING VALUES")
print(df.isnull().sum())

# Statistical summary
print("\n6. STATISTICAL SUMMARY")
print(df.describe(include="all").to_string())

# Unique values in selected columns
print("\n7. UNIQUE VALUES")

for column in ["Location", "ChargerID"]:
    if column in df.columns:
        print(f"\n{column}:")
        print(df[column].value_counts().head(20))

print("\n========================================")
print("       DATASET INSPECTION COMPLETED")
print("========================================")
