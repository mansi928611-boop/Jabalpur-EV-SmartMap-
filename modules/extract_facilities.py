
from pyrosm import OSM
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

PBF_FILE = BASE_DIR / "data/raw/central-zone-latest.osm.pbf"
OUTPUT_DIR = BASE_DIR / "data/processed"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

bbox = [79.30, 22.50, 80.80, 23.80]

print("Reading Jabalpur OSM data...")

osm = OSM(str(PBF_FILE), bounding_box=bbox)
pois = osm.get_pois()

# Potential EV charging installation locations
candidate_types = ["fuel", "parking"]

candidates = pois[
    pois["amenity"].isin(candidate_types)
].copy()

# Extract coordinates
# Convert to projected CRS before calculating centroid
projected = candidates.to_crs(epsg=32644)

# Calculate centroid and convert back to latitude-longitude
centroids = projected.geometry.centroid.to_crs(epsg=4326)

candidates["longitude"] = centroids.x
candidates["latitude"] = centroids.y

# Save CSV
output_file = OUTPUT_DIR / "jabalpur_potential_ev_sites.csv"

candidates.drop(columns="geometry").to_csv(
    output_file,
    index=False
)

print("\nPotential EV sites extracted:", len(candidates))
print("Fuel locations:", (candidates["amenity"] == "fuel").sum())
print("Parking locations:", (candidates["amenity"] == "parking").sum())

print("\nSaved file:", output_file)

print("\nExtracted locations:")
print(
    candidates[["amenity", "name", "latitude", "longitude"]]
    .to_string(index=False)
)
