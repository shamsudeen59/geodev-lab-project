
"""
Batch clip Garatu raster datasets to the Garatu Ward boundary.

Run from the project root:
    uv run python month-03/week-13/batch_clip.py
"""

from pathlib import Path
import logging
import time

import geopandas as gpd
import numpy as np
import rasterio
from rasterio.mask import mask
from shapely.geometry import box, mapping


# --------------------------------------------------
# SETTINGS
# --------------------------------------------------

INPUT_FOLDER = Path("data/raw/garatu_rasters_batch")
BOUNDARY_FILE = Path("data/processed/garatu_ward.gpkg")
BOUNDARY_LAYER = "garatu_ward"

OUTPUT_FOLDER = Path("data/processed/garatu_clipped_rasters")
SUMMARY_FILE = Path("month-03/week-13/batch_clip_summary.csv")
LOG_FILE = Path("month-03/week-13/batch_clip.log")

OVERWRITE = False


# --------------------------------------------------
# LOGGING
# --------------------------------------------------

LOG_FILE.parent.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE, mode="a", encoding="utf-8"),
        logging.StreamHandler(),
    ],
    force=True,
)


# --------------------------------------------------
# FUNCTIONS
# --------------------------------------------------

def load_boundary():
    """Read and validate the Garatu Ward boundary."""

    if not BOUNDARY_FILE.exists():
        raise FileNotFoundError(
            f"Boundary file not found: {BOUNDARY_FILE}"
        )

    boundary = gpd.read_file(
        BOUNDARY_FILE,
        layer=BOUNDARY_LAYER,
    )

    if boundary.empty:
        raise ValueError("The Garatu Ward boundary is empty.")

    if boundary.crs is None:
        raise ValueError("The Garatu Ward boundary has no CRS.")

    return boundary


def get_output_nodata(src):
    """Choose a suitable NoData value for the clipped raster."""

    if src.nodata is not None:
        return src.nodata

    dtype = np.dtype(src.dtypes[0])

    if np.issubdtype(dtype, np.integer):
        if np.issubdtype(dtype, np.unsignedinteger):
            return np.iinfo(dtype).max
        return np.iinfo(dtype).min

    return np.nan


def clip_one_raster(raster_path, boundary):
    """Clip one raster to the Garatu Ward boundary."""

    output_path = OUTPUT_FOLDER / f"{raster_path.stem}_clipped.tif"

    if output_path.exists() and not OVERWRITE:
        logging.info("SKIPPED: %s already exists", raster_path.name)

        return {
            "file": raster_path.name,
            "status": "skipped",
            "width": None,
            "height": None,
            "crs": None,
            "output": str(output_path),
        }

    with rasterio.open(raster_path) as src:

        if src.crs is None:
            raise ValueError("Raster has no CRS.")

        # Reproject the ward boundary to this raster's CRS.
        boundary_projected = boundary.to_crs(src.crs)

        # Combine the boundary geometries.
        ward_geometry = boundary_projected.geometry.union_all()

        # Confirm that the raster overlaps the ward boundary.
        raster_bounds = box(*src.bounds)

        if not ward_geometry.intersects(raster_bounds):
            raise ValueError(
                "Raster does not overlap the Garatu Ward boundary."
            )

        # Clip the raster.
        clipped, clipped_transform = mask(
            src,
            [mapping(ward_geometry)],
            crop=True,
            nodata=get_output_nodata(src),
            filled=True,
        )

        # Update raster metadata for the clipped output.
        output_metadata = src.meta.copy()
        output_metadata.update(
            {
                "driver": "GTiff",
                "height": clipped.shape[1],
                "width": clipped.shape[2],
                "transform": clipped_transform,
                "nodata": get_output_nodata(src),
            }
        )

        # Save the clipped raster.
        with rasterio.open(
            output_path,
            "w",
            **output_metadata,
        ) as destination:
            destination.write(clipped)

    logging.info(
        "DONE: %s | width: %s | height: %s",
        raster_path.name,
        clipped.shape[2],
        clipped.shape[1],
    )

    return {
        "file": raster_path.name,
        "status": "done",
        "width": clipped.shape[2],
        "height": clipped.shape[1],
        "crs": str(src.crs),
        "output": str(output_path),
    }


# --------------------------------------------------
# MAIN FUNCTION
# --------------------------------------------------

def main():
    """Batch clip all raster files and create a processing summary."""

    start_time = time.time()

    OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)

    logging.info("Starting Garatu raster batch clipping.")

    boundary = load_boundary()

    raster_files = sorted(
        path
        for path in INPUT_FOLDER.iterdir()
        if path.is_file() and path.suffix.lower() == ".tif"
    )

    logging.info("Found %s raster files.", len(raster_files))

    results = []

    for raster_path in raster_files:
        try:
            result = clip_one_raster(raster_path, boundary)
            results.append(result)

        except Exception:
            logging.exception("FAILED: %s", raster_path.name)

            results.append(
                {
                    "file": raster_path.name,
                    "status": "failed",
                    "width": None,
                    "height": None,
                    "crs": None,
                    "output": None,
                }
            )

    summary = gpd.pd.DataFrame(results)

    summary.to_csv(SUMMARY_FILE, index=False)

    elapsed = time.time() - start_time

    logging.info("Batch clipping completed.")
    logging.info("Summary saved to %s", SUMMARY_FILE)
    logging.info("Elapsed time: %.2f seconds", elapsed)

    print("\nBATCH CLIPPING SUMMARY")
    print(summary.to_string(index=False))


if __name__ == "__main__":
    main()
