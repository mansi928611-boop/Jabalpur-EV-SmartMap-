
import pandas as pd
import folium
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = BASE_DIR / "data/processed/jabalpur_ev_sites_cleaned.csv"
OUTPUT_FILE = BASE_DIR / "outputs/jabalpur_ev_sites_map.html"

print("Loading cleaned dataset...")

df = pd.read_csv(INPUT_FILE)

# Jabalpur map center
map_center = [
    df["latitude"].mean(),
    df["longitude"].mean()
]

# Create map
m = folium.Map(
    location=map_center,
    zoom_start=12,
    tiles="OpenStreetMap"
)

# Plot locations
for _, row in df.iterrows():

    if row["amenity"] == "fuel":
        color = "blue"
        location_type = "Fuel Station"

    elif row["amenity"] == "parking":
        color = "green"
        location_type = "Parking"

    else:
        continue

    folium.Marker(
        location=[row["latitude"], row["longitude"]],
        popup=f"""
        Name: {row['name']}<br>
        Type: {location_type}
        """,
        tooltip=row["name"],
        icon=folium.Icon(
            color=color,
            icon="info-sign"
        )
    ).add_to(m)

# Create output folder
OUTPUT_FILE.parent.mkdir(
    parents=True,
    exist_ok=True
)

# Save map
m.save(str(OUTPUT_FILE))

print("\nGEOSPATIAL ANALYSIS COMPLETE")
print("Total locations:", len(df))
print("Fuel stations:", (df["amenity"] == "fuel").sum())
print("Parking locations:", (df["amenity"] == "parking").sum())
print("Map saved:", OUTPUT_FILE)

