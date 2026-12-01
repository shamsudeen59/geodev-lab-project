
"""
Verify the clipped Garatu raster outputs.

Run from the project root:
    uv run python month-03/week-13/verify_clipped_rasters.py
"""

from pathlib import Path

import geopandas as gpd
import numpy as np
import rasterio
from rasterio.features import geometry_mask


OUTPUT_FOLDER = Path("data/processed/garatu_clipped_rasters")
BOUNDARY_FILE = Path("data/processed/garatu_ward.gpkg")
BOUNDARY_LAYER = "garatu_ward"


def verify_raster(raster_path, boundary):
    """Check raster metadata and confirm pixels outside the ward are masked."""

    with rasterio.open(raster_path) as src:
        boundary_projected = boundary.to_crs(src.crs)
        geometries = [
            geometry.__geo_interface__
            for geometry in boundary_projected.geometry
        ]

        inside = geometry_mask(
            geometries,
            out_shape=(src.height, src.width),
            transform=src.transform,
            invert=True,
        )

        data = src.read(1)

        if src.nodata is None:
            valid = np.ones(data.shape, dtype=bool)
        elif np.isnan(src.nodata):
            valid = np.isfinite(data)
        else:
            valid = data != src.nodata

        outside_valid = (~inside) & valid

        print(f"\nFILE: {raster_path.name}")
        print("CRS:", src.crs)
        print("Dimensions:", src.width, "x", src.height)
        print("Bounds:", src.bounds)
        print("NoData:", src.nodata)
        print("Valid pixels:", int(valid.sum()))
        print("Valid pixels outside ward:", int(outside_valid.sum()))

        if valid.sum() == 0:
            print("RESULT: FAILED - no valid raster pixels.")
        elif outside_valid.sum() == 0:
            print("RESULT: PASSED")
        else:
            print("RESULT: CHECK - valid pixels found outside ward.")


def main():
    """Verify every clipped raster against the Garatu Ward boundary."""

    boundary = gpd.read_file(
        BOUNDARY_FILE,
        layer=BOUNDARY_LAYER,
    )

    raster_files = sorted(OUTPUT_FOLDER.glob("*_clipped.tif"))

    print("Found", len(raster_files), "clipped rasters.")

    for raster_path in raster_files:
        try:
            verify_raster(raster_path, boundary)
        except Exception as error:
            print(f"\nFAILED TO VERIFY {raster_path.name}: {error}")


if __name__ == "__main__":
    main()
