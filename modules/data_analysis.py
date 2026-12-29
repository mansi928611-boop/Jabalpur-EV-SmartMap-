
import pandas as pd
from pathlib import Path

# Project folder location
BASE_DIR = Path(__file__).resolve().parent.parent

# Input and output files
INPUT_FILE = BASE_DIR / "data" / "processed" / "jabalpur_ev_stations.csv"
OUTPUT_FILE = BASE_DIR / "data" / "processed" / "jabalpur_cleaned.csv"

# Check whether CSV exists
if not INPUT_FILE.exists():
    print("Error: CSV file not found!")
    print("Please check your data_collection.py output.")
    raise SystemExit

# Read CSV data
df = pd.read_csv(INPUT_FILE)

print("\n===== ORIGINAL DATA =====")
print("Total records:", len(df))

# Remove duplicate stations
df = df.drop_duplicates(
    subset=["osm_type", "osm_id"],
    keep="first"
)

# Remove records without coordinates
df = df.dropna(subset=["latitude", "longitude"])

# Convert coordinates to numeric
df["latitude"] = pd.to_numeric(df["latitude"], errors="coerce")
df["longitude"] = pd.to_numeric(df["longitude"], errors="coerce")

# Remove invalid coordinates
df = df.dropna(subset=["latitude", "longitude"])

# Keep only approximate Jabalpur study area
df = df[
    df["latitude"].between(22.95, 23.35)
    & df["longitude"].between(79.75, 80.15)
]

# Save cleaned data
OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
df.to_csv(OUTPUT_FILE, index=False)

print("\n===== CLEANED DATA =====")
print("Total valid stations:", len(df))
print("Missing values:\n", df.isnull().sum())
print("\nData saved to:", OUTPUT_FILE)
print("\nData cleaning completed!")
