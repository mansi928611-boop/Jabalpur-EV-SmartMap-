
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = BASE_DIR / "data" / "processed" / "jabalpur_ev_sites_cleaned.csv"

print("Loading cleaned dataset...")

df = pd.read_csv(INPUT_FILE)

# Basic information
print("\n--- DATASET SUMMARY ---")
print("Total records:", len(df))
print("Columns:", list(df.columns))

# Missing values
print("\n--- MISSING VALUES ---")
print(df.isnull().sum())

# Duplicate records
print("\n--- DUPLICATE RECORDS ---")
print("Duplicates:", df.duplicated().sum())

# Location categories
print("\n--- LOCATION DISTRIBUTION ---")
print(df["amenity"].value_counts())

# Coordinate statistics
print("\n--- COORDINATE STATISTICS ---")
print(df[["latitude", "longitude"]].describe())

# Bar chart
df["amenity"].value_counts().plot(
    kind="bar",
    figsize=(8, 5)
)

plt.title("Potential EV Sites in Jabalpur")
plt.xlabel("Location Type")
plt.ylabel("Number of Locations")
plt.xticks(rotation=0)
plt.tight_layout()
plt.show()

# Geographic distribution
plt.figure(figsize=(9, 6))

for category, group in df.groupby("amenity"):
    plt.scatter(
        group["longitude"],
        group["latitude"],
        label=category,
        alpha=0.7
    )

plt.title("Geographic Distribution of EV Sites")
plt.xlabel("Longitude")
plt.ylabel("Latitude")
plt.legend()
plt.grid()
plt.tight_layout()
plt.show()
print("\nEDA COMPLETED SUCCESSFULLY")
