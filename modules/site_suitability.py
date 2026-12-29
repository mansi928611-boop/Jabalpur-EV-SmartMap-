
import pandas as pd
from pathlib import Path

# Project directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Input and output files
INPUT_FILE = BASE_DIR / "data" / "processed" / "jabalpur_ev_sites_cleaned.csv"

OUTPUT_FILE = BASE_DIR / "data" / "processed" / "jabalpur_site_suitability.csv"

print("Loading cleaned EV site dataset...")

df = pd.read_csv(INPUT_FILE)

# Check required columns
required_columns = ["name", "latitude", "longitude", "amenity"]

for col in required_columns:
    if col not in df.columns:
        raise ValueError(f"Missing required column: {col}")

# Convert coordinates
df["latitude"] = pd.to_numeric(df["latitude"], errors="coerce")
df["longitude"] = pd.to_numeric(df["longitude"], errors="coerce")

df = df.dropna(subset=["latitude", "longitude"]).copy()

# Identify location types
df["site_type"] = df["amenity"].map({
    "fuel": "Fuel Station",
    "parking": "Parking Location"
}).fillna("Other")

# Assign preliminary candidate scores
def calculate_score(row):

    score = 0

    if row["amenity"] == "fuel":
        score += 50

    elif row["amenity"] == "parking":
        score += 40

    if pd.notna(row["name"]) and row["name"] != "Name unavailable":
        score += 10

    if pd.notna(row.get("operator")):
        score += 10

    if pd.notna(row.get("opening_hours")):
        score += 10

    return score

df["suitability_score"] = df.apply(calculate_score, axis=1)

# Rank candidate locations
df["site_rank"] = (
    df["suitability_score"]
    .rank(method="dense", ascending=False)
    .astype(int)
)

# Categorize preliminary scores
def classify_site(score):

    if score >= 70:
        return "High Priority"

    elif score >= 50:
        return "Medium Priority"

    return "Low Priority"

df["suitability_category"] = df["suitability_score"].apply(
    classify_site
)

# Sort results
df = df.sort_values(
    by="suitability_score",
    ascending=False
)

# Save results
OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
df.to_csv(OUTPUT_FILE, index=False)

# Display summary
print("\n===== SITE SUITABILITY ANALYSIS =====")
print("Total candidate sites:", len(df))

print("\nSite types:")
print(df["site_type"].value_counts())

print("\nSuitability categories:")
print(df["suitability_category"].value_counts())

print("\nTop 10 candidate locations:")
print(
    df[[
        "name",
        "site_type",
        "suitability_score",
        "suitability_category",
        "site_rank"
    ]].head(10).to_string(index=False)
)

print("\nResults saved to:", OUTPUT_FILE)
print("\nSITE SUITABILITY ANALYSIS COMPLETED!")
