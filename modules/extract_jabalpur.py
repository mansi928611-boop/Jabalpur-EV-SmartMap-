from pyrosm import OSM
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

PBF_FILE = BASE_DIR / "data/raw/central-zone-latest.osm.pbf"

bbox = [79.30, 22.50, 80.80, 23.80]

osm = OSM(str(PBF_FILE), bounding_box=bbox)

pois = osm.get_pois()

print("Total POIs:", len(pois))
print("\nAvailable columns:")
print(pois.columns.tolist())

print("\nAvailable amenities:")
if "amenity" in pois.columns:
    print(pois["amenity"].value_counts().head(20))