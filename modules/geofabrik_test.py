
from pyrosm import get_data

print("Searching for a suitable OpenStreetMap extract...")

try:
    fp = get_data("central-zone")
    print("Download successful!")
    print("File location:", fp)

except Exception as e:
    print("Download failed:", e)
