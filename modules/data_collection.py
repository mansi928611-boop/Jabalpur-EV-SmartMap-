
import requests
import json
import pandas as pd
from pathlib import Path
from datetime import datetime
import time

# 1. PROJECT PATHS

BASE_DIR = Path(__file__).resolve().parent.parent

RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"

RAW_DIR.mkdir(parents=True, exist_ok=True)
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

RAW_FILE = RAW_DIR / "jabalpur_raw.json"
CSV_FILE = PROCESSED_DIR / "jabalpur_ev_stations.csv"


# 2. JABALPUR STUDY AREA

SOUTH = 22.50
WEST = 79.30
NORTH = 23.80
EAST = 80.80

BBOX = f"{SOUTH},{WEST},{NORTH},{EAST}"


# 3. OVERPASS SERVERS

SERVERS = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.private.coffee/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter"
]


# 4. IMPROVED OSM QUERY

query = f"""
[out:json][timeout:180];
(
  nwr["amenity"="charging_station"]({BBOX});

  nwr["amenity"="device_charging_station"]({BBOX});

  nwr["man_made"="charge_point"]({BBOX});

  nwr["power"="outlet"]["socket:type2"]({BBOX});

  nwr["power"="outlet"]["socket:ccs"]({BBOX});

  nwr["power"="outlet"]["socket:chademo"]({BBOX});
);
out center tags;
"""


# 5. DATA COLLECTION

def collect_data():

    print("\n================================")
    print("EV SMARTMAP - JABALPUR")
    print("DATA COLLECTION")
    print("================================")

    data = None

    for server in SERVERS:

        try:

            print("\nConnecting:", server)

            response = requests.post(
                server,
                data={"data": query},
                timeout=(30, 210),
                headers={
                    "User-Agent": "EV-SmartMap-Student-Project/1.0"
                }
            )

            response.raise_for_status()

            result = response.json()

            if "elements" in result:

                data = result

                print("\nAPI response received!")
                break

        except requests.RequestException as error:

            print("Server connection error:", error)

        except ValueError:

            print("Invalid JSON response.")

        time.sleep(2)

    if data is None:

        print("\nAll API servers failed.")
        return

    # 6. SAVE RAW JSON

    with open(RAW_FILE, "w", encoding="utf-8") as file:

        json.dump(
            data,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\nRaw JSON saved.")

    print(
        "Total OSM elements received:",
        len(data["elements"])
    )

    if "remark" in data:

        print("API remark:", data["remark"])

    # 7. EXTRACT STATION INFORMATION

    stations = []

    for element in data["elements"]:

        tags = element.get("tags", {})

        if element["type"] == "node":

            lat = element.get("lat")
            lon = element.get("lon")

        else:

            center = element.get("center", {})

            lat = center.get("lat")
            lon = center.get("lon")

        if lat is None or lon is None:
            continue

        station = {

            "osm_type": element.get("type"),

            "osm_id": element.get("id"),

            "name": tags.get("name", "Unknown"),

            "operator": tags.get("operator", "Unknown"),

            "brand": tags.get("brand", "Unknown"),

            "latitude": lat,

            "longitude": lon,

            "capacity": tags.get("capacity", ""),

            "power": tags.get(
                "charging_station:output",
                tags.get("socket:type2:output", "")
            ),

            "socket_type": ", ".join(
                key.replace("socket:", "")
                for key in tags
                if key.startswith("socket:")
                and not key.endswith(":output")
            ),

            "opening_hours": tags.get("opening_hours", ""),

            "address": tags.get("addr:street", ""),

            "tags_json": json.dumps(
                tags,
                ensure_ascii=False
            )
        }

        stations.append(station)

    # 8. CREATE DATAFRAME

    columns = [
        "osm_type",
        "osm_id",
        "name",
        "operator",
        "brand",
        "latitude",
        "longitude",
        "capacity",
        "power",
        "socket_type",
        "opening_hours",
        "address",
        "tags_json"
    ]

    df = pd.DataFrame(stations, columns=columns)

    # 9. REMOVE DUPLICATES

    if not df.empty:

        df = df.drop_duplicates(
            subset=["osm_type", "osm_id"]
        )

        df = df.reset_index(drop=True)

    # 10. SAVE CSV

    df.to_csv(
        CSV_FILE,
        index=False,
        encoding="utf-8-sig"
    )

    # 11. FINAL REPORT

    print("\n================================")
    print("DATA COLLECTION REPORT")
    print("================================")

    print("City: Jabalpur")
    print("State: Madhya Pradesh")
    print("Source: OpenStreetMap")

    print(
        "Collection date:",
        datetime.now().strftime("%d-%m-%Y %H:%M")
    )

    print("Raw OSM elements:", len(data["elements"]))
    print("Records with coordinates:", len(stations))
    print("Unique records:", len(df))

    print("\nJSON:", RAW_FILE)
    print("CSV:", CSV_FILE)

    if df.empty:

        print("\nNo EV charging records found in OSM.")

        print(
            "This may indicate missing OSM mapping, "
            "not necessarily absence of real stations."
        )

    else:

        print("\nCOLLECTED EV STATIONS:")

        print(
            df[
                ["name", "operator", "latitude", "longitude"]
            ].to_string(index=False)
        )

    print("\nDATA COLLECTION COMPLETED!")


if __name__ == "__main__":

    collect_data()
