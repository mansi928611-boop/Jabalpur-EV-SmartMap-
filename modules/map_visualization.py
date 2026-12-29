
import pandas as pd
import folium
from pathlib import Path
import html

# =====================================
# 1. PROJECT PATHS
# =====================================

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = (
    BASE_DIR / "data" / "processed" /
    "jabalpur_site_suitability.csv"
)

OUTPUT_DIR = BASE_DIR / "outputs"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_FILE = OUTPUT_DIR / "jabalpur_ev_smartmap.html"

print("Loading site suitability data...")

# =====================================
# 2. LOAD DATA
# =====================================

if not INPUT_FILE.exists():
    raise FileNotFoundError(f"CSV file not found: {INPUT_FILE}")

df = pd.read_csv(INPUT_FILE)

print("\nAvailable columns:")
print(df.columns.tolist())

# =====================================
# 3. VALIDATE COLUMNS
# =====================================

required_columns = [
    "name",
    "amenity",
    "latitude",
    "longitude",
    "site_type",
    "suitability_score",
    "suitability_category",
    "site_rank"
]

for col in required_columns:
    if col not in df.columns:
        raise ValueError(f"Missing column: {col}")

# =====================================
# 4. CLEAN DATA
# =====================================

df["latitude"] = pd.to_numeric(
    df["latitude"], errors="coerce"
)

df["longitude"] = pd.to_numeric(
    df["longitude"], errors="coerce"
)

df["site_rank"] = pd.to_numeric(
    df["site_rank"], errors="coerce"
)

df = df.dropna(
    subset=[
        "latitude",
        "longitude",
        "suitability_score",
        "suitability_category",
        "site_rank"
    ]
).copy()

# =====================================
# 5. CREATE MAP
# =====================================

m = folium.Map(
    location=[23.18, 79.95],
    zoom_start=12,
    tiles="OpenStreetMap"
)

# Separate layers

fuel_layer = folium.FeatureGroup(
    name="Fuel Stations"
)

parking_layer = folium.FeatureGroup(
    name="Parking Locations"
)

other_layer = folium.FeatureGroup(
    name="Other Locations"
)

# =====================================
# 6. ADD LOCATION MARKERS
# =====================================

missing_names = 0

for index, row in df.iterrows():

    # Coordinates

    lat = float(row["latitude"])
    lon = float(row["longitude"])

    # Location name

    name = row["name"]

    if pd.isna(name) or str(name).strip() == "":
        name = row.get("operator")

    if pd.isna(name) or str(name).strip() == "":
        name = row.get("brand")

    if pd.isna(name) or str(name).strip() == "":
        missing_names += 1
        name = (
            f"Unnamed Site {index + 1}"
        )

    name = html.escape(str(name))

    # Site information

    site_type = html.escape(str(row["site_type"]))

    score = html.escape(str(row["suitability_score"]))

    priority = html.escape(
        str(row["suitability_category"])
    )

    rank = int(row["site_rank"])

    # =================================
    # POPUP INFORMATION
    # =================================

    popup_html = f"""
    <div style="width:270px; font-family:Arial;">

        <h3 style="color:#1565C0;">
            {name}
        </h3>

        <hr>

        <b>Site Type:</b> {site_type}<br><br>

        <b>Suitability Score:</b> {score}<br><br>

        <b>Priority:</b> {priority}<br><br>

        <b>Rank:</b> {rank}<br><br>

        <b>Latitude:</b> {lat:.6f}<br><br>

        <b>Longitude:</b> {lon:.6f}

    </div>
    """

    popup = folium.Popup(
        popup_html,
        max_width=350
    )

    # =================================
    # SELECT LAYER
    # =================================

    amenity_type = str(row["amenity"]).strip().lower()

    if amenity_type == "fuel":
        layer = fuel_layer

    elif amenity_type == "parking":
        layer = parking_layer

    else:
        layer = other_layer

    # =================================
    # RANK-BASED MARKER COLOURS
    # =================================

    if rank == 1:
        color = "green"

    elif rank == 2:
        color = "orange"

    else:
        color = "red"

    # =================================
    # CREATE MARKER
    # =================================

    folium.Marker(
        location=[lat, lon],
        popup=popup,
        tooltip=name,
        icon=folium.Icon(
            color=color,
            icon="info-sign"
        )
    ).add_to(layer)

# =====================================
# 7. ADD LAYERS TO MAP
# =====================================

fuel_layer.add_to(m)
parking_layer.add_to(m)
other_layer.add_to(m)

folium.LayerControl(
    collapsed=False
).add_to(m)

# =====================================
# 8. FIT MAP BOUNDS
# =====================================

if not df.empty:

    bounds = [
        [
            df["latitude"].min(),
            df["longitude"].min()
        ],
        [
            df["latitude"].max(),
            df["longitude"].max()
        ]
    ]

    m.fit_bounds(bounds)

# =====================================
# 9. SAVE MAP
# =====================================

m.save(str(OUTPUT_FILE))

# =====================================
# 10. FINAL REPORT
# =====================================

print("\n====================================")
print("JABALPUR EV SMARTMAP GENERATED")
print("====================================")

print("Total locations:", len(df))

print("Missing location names:", missing_names)

print(
    "Fuel stations:",
    (df["amenity"].astype(str).str.lower() == "fuel").sum()
)

print(
    "Parking locations:",
    (df["amenity"].astype(str).str.lower() == "parking").sum()
)

print("\nPriority distribution:")

print(
    df["suitability_category"].value_counts()
)

print("\nRank distribution:")

print(
    df["site_rank"].value_counts().sort_index()
)

print("\nMap saved at:")
print(OUTPUT_FILE)

print("\nSUCCESS! EV SMARTMAP GENERATED.")
