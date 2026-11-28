
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
from rasterio.mask import mask

ROOT = Path(__file__).resolve().parents[2]

ward_path = ROOT / "data/processed/garatu_ward.gpkg"

rasters = {
    "Elevation": ROOT / "data/processed/garatu_dem_clipped.tif",
    "NDVI": ROOT / "data/processed/garatu_ndvi.tif",
}

output_path = (
    ROOT / "data/processed/garatu_raster_statistics.csv"
)

# --------------------------------------------------
# STEP 1: LOAD GARATU WARD
# --------------------------------------------------

ward = gpd.read_file(
    ward_path,
    layer="garatu_ward"
)

if ward.empty or ward.crs is None:
    raise ValueError("Invalid Garatu Ward boundary.")

results = []

# --------------------------------------------------
# STEP 2: CALCULATE STATISTICS FOR EACH RASTER
# --------------------------------------------------

for raster_name, raster_path in rasters.items():

    if not raster_path.exists():
        raise FileNotFoundError(raster_path)

    print(f"\nProcessing {raster_name}...")

    with rasterio.open(raster_path) as src:

        if src.crs is None:
            raise ValueError(
                f"{raster_name} raster has no CRS."
            )

        ward_projected = ward.to_crs(src.crs)

        clipped, _ = mask(
            src,
            ward_projected.geometry,
            crop=True,
            filled=False
        )

        data = clipped[0]

        values = data.compressed().astype("float64")

        values = values[np.isfinite(values)]

        if src.nodata is not None:
            values = values[values != src.nodata]

        if values.size == 0:
            raise ValueError(
                f"No valid pixels found in {raster_name}."
            )

        minimum = float(np.min(values))
        maximum = float(np.max(values))
        mean = float(np.mean(values))
        std_dev = float(np.std(values))

        results.append({
            "raster": raster_name,
            "minimum": minimum,
            "maximum": maximum,
            "mean": mean,
            "standard_deviation": std_dev,
            "valid_pixel_count": int(values.size)
        })

        print("Minimum:", minimum)
        print("Maximum:", maximum)
        print("Mean:", mean)
        print("Standard deviation:", std_dev)
        print("Valid pixels:", values.size)

# --------------------------------------------------
# STEP 3: SAVE RESULTS TO CSV
# --------------------------------------------------

statistics = pd.DataFrame(results)

statistics.to_csv(
    output_path,
    index=False
)

print("\n========== ZONAL STATISTICS ==========")
print(statistics.to_string(index=False))

print("\nSUCCESS: Zonal statistics completed.")
print("Saved:", output_path)
