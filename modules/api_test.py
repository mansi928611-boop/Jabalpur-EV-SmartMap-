
import requests

url = "https://maps.mail.ru/osm/tools/overpass/api/interpreter"

query = """
[out:json][timeout:90];
node["amenity"="charging_station"](22.50,79.30,23.80,80.80);
out body;
"""

try:

    response = requests.post(
        url,
        data={"data": query},
        headers={
            "User-Agent": "EV-SmartMap/1.0",
            "Accept": "application/json"
        },
        timeout=120
    )

    print("HTTP STATUS:", response.status_code)
    print("CONTENT TYPE:", response.headers.get("Content-Type"))

    print("\nSERVER RESPONSE:")
    print(response.text[:1000])

except requests.RequestException as error:

    print("CONNECTION ERROR:", error)
