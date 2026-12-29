
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = BASE_DIR / "data/processed/jabalpur_potential_ev_sites.csv"
OUTPUT_FILE = BASE_DIR / "data/processed/jabalpur_ev_sites_cleaned.csv"

print("Loading dataset...")

df = pd.read_csv(INPUT_FILE)

print("Original records:", len(df))

# Remove missing coordinates
df = df.dropna(subset=["latitude", "longitude"])

# Remove invalid coordinates
df = df[
    df["latitude"].between(22.50, 23.80) &
    df["longitude"].between(79.30, 80.80)
]

# Remove duplicate coordinates
df = df.drop_duplicates(
    subset=["latitude", "longitude"]
)

# Fill missing names
df["name"] = df["name"].fillna("Name unavailable")

# Save cleaned dataset
df.to_csv(OUTPUT_FILE, index=False)

print("\nDATA CLEANING COMPLETE")
print("Original records:", 30)
print("Cleaned records:", len(df))
print("Fuel stations:", (df["amenity"] == "fuel").sum())
print("Parking locations:", (df["amenity"] == "parking").sum())
print("Saved:", OUTPUT_FILE)
