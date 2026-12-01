
"""
Inspect raster files for the Week 13 Garatu batch-processing challenge.

Run from the project root:
    uv run python month-03/week-13/inspect_rasters.py
"""

from pathlib import Path

import rasterio

INPUT_FOLDER = Path("data/raw/garatu_rasters_batch")

for raster_path in sorted(INPUT_FOLDER.glob("*")):
    if not raster_path.is_file():
        continue

    print(f"\nFILE: {raster_path.name}")

    try:
        with rasterio.open(raster_path) as src:
            print("CRS:", src.crs)
            print("Bounds:", src.bounds)
            print("Resolution:", src.res)
            print("Width:", src.width)
            print("Height:", src.height)
            print("Bands:", src.count)
            print("NoData:", src.nodata)

    except Exception as error:
        print("Could not open:", error)
