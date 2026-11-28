
from pathlib import Path

import geopandas as gpd
import numpy as np
import rasterio

ROOT = Path(__file__).resolve().parents[2]

facilities_path = (
    ROOT / "data/processed/garatu_facilities.gpkg"
)

elevation_path = (
    ROOT / "data/processed/garatu_dem_clipped.tif"
)

ndvi_path = (
    ROOT / "data/processed/garatu_ndvi.tif"
)

output_path = (
    ROOT / "data/processed/garatu_facilities_raster_values.gpkg"
)

# --------------------------------------------------
# STEP 1: LOAD HEALTH FACILITIES
# --------------------------------------------------

facilities = gpd.read_file(
    facilities_path,
    layer="garatu_facilities"
)

if facilities.empty:
    raise ValueError("No health facilities were found.")

if facilities.crs is None:
    raise ValueError("Facilities layer has no CRS.")

if not facilities.geom_type.eq("Point").all():
    raise ValueError(
        "The facilities layer must contain Point geometries."
    )

print("Facilities loaded:", len(facilities))

# --------------------------------------------------
# STEP 2: CREATE RASTER SAMPLING FUNCTION
# --------------------------------------------------

def sample_raster(raster_path, points):

    values = []

    with rasterio.open(raster_path) as src:

        if src.crs is None:
            raise ValueError(
                f"Raster has no CRS: {raster_path}"
            )

        points_projected = points.to_crs(src.crs)

        coordinates = [
            (point.x, point.y)
            for point in points_projected.geometry
        ]

        samples = src.sample(
            coordinates,
            masked=True
        )

        for sample in samples:

            value = sample[0]

            if np.ma.is_masked(value):
                values.append(np.nan)
                continue

            value = float(value)

            if not np.isfinite(value):
                values.append(np.nan)
                continue

            if src.nodata is not None and value == src.nodata:
                values.append(np.nan)
                continue

            values.append(value)

    return values

# --------------------------------------------------
# STEP 3: EXTRACT ELEVATION VALUES
# --------------------------------------------------

print("\nExtracting elevation values...")

facilities["elevation_m"] = sample_raster(
    elevation_path,
    facilities
)

# --------------------------------------------------
# STEP 4: EXTRACT NDVI VALUES
# --------------------------------------------------

print("Extracting NDVI values...")

facilities["ndvi"] = sample_raster(
    ndvi_path,
    facilities
)

# --------------------------------------------------
# STEP 5: CHECK RESULTS
# --------------------------------------------------

print("\n========== FACILITY RASTER VALUES ==========")

print(
    facilities[
        ["elevation_m", "ndvi"]
    ].describe()
)

print("\nMissing elevation values:")
print(facilities["elevation_m"].isna().sum())

print("\nMissing NDVI values:")
print(facilities["ndvi"].isna().sum())

# --------------------------------------------------
# STEP 6: SAVE OUTPUT
# --------------------------------------------------

if output_path.exists():
    output_path.unlink()

facilities.to_file(
    output_path,
    layer="facilities_raster_values",
    driver="GPKG"
)

print("\nSUCCESS: Facility raster extraction completed.")
print("Facilities processed:", len(facilities))
print("Saved:", output_path)
