
from pathlib import Path

# Input folder
folder = Path("data/raw/lga_facilities")

print("Folder exists:", folder.exists())

# List all CSV files
for path in sorted(folder.glob("*.csv")):
    print(path.name, "| stem:", path.stem, "| suffix:", path.suffix)

# Create output folder
output = Path("data/processed") / "lga_points"
output.mkdir(parents=True, exist_ok=True)

print("Output folder ready:", output)
