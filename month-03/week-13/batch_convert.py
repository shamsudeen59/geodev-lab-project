
"""
Batch convert LGA facility CSV files into GeoPackage point layers.

Run from the project root:
    uv run python month-03/week-13/batch_convert.py
"""

from pathlib import Path
import logging
import time

import pandas as pd
import geopandas as gpd


# --------------------------------------------------
# SETTINGS
# --------------------------------------------------

INPUT_FOLDER = Path("data/raw/lga_facilities")
OUTPUT_FOLDER = Path("data/processed/lga_points")
SUMMARY_FILE = Path("month-03/week-13/batch_summary.csv")
LOG_FILE = Path("month-03/week-13/batch_run.log")

WORKING_CRS = "EPSG:32631"
OVERWRITE = False


# --------------------------------------------------
# LOGGING
# --------------------------------------------------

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

def csv_to_points(csv_path):
    """Read a facility CSV and convert its coordinates to a point GeoDataFrame."""

    table = pd.read_csv(csv_path)

    # Standardise different column names.
    table = table.rename(
        columns={
            "lat": "latitude",
            "lon": "longitude",
            "facility": "name",
        }
    )

    required_columns = ["latitude", "longitude"]

    for column in required_columns:
        if column not in table.columns:
            raise ValueError(
                f"Missing required column '{column}' in {csv_path.name}"
            )

    table["latitude"] = pd.to_numeric(table["latitude"], errors="coerce")
    table["longitude"] = pd.to_numeric(table["longitude"], errors="coerce")

    if table[required_columns].isna().any().any():
        raise ValueError(
            f"Missing or invalid coordinate values in {csv_path.name}"
        )

    points = gpd.GeoDataFrame(
        table,
        geometry=gpd.points_from_xy(
            table["longitude"],
            table["latitude"],
        ),
        crs="EPSG:4326",
    )

    points = points.to_crs(WORKING_CRS)

    return points


def process_one(csv_path):
    """Convert one CSV file and return its processing result."""

    output_path = OUTPUT_FOLDER / f"{csv_path.stem}.gpkg"

    if output_path.exists() and not OVERWRITE:
        logging.info("SKIPPED: %s already exists", csv_path.name)

        return {
            "file": csv_path.name,
            "status": "skipped",
            "points": None,
        }

    points = csv_to_points(csv_path)

    points.to_file(
        output_path,
        layer="facilities",
        driver="GPKG",
    )

    logging.info(
        "DONE: %s | %s points",
        csv_path.name,
        len(points),
    )

    return {
        "file": csv_path.name,
        "status": "done",
        "points": len(points),
    }


# --------------------------------------------------
# MAIN FUNCTION
# --------------------------------------------------

def main():
    """Process every CSV file and save a summary of the batch run."""

    start_time = time.time()

    INPUT_FOLDER.mkdir(parents=True, exist_ok=True)
    OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)
    SUMMARY_FILE.parent.mkdir(parents=True, exist_ok=True)
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)

    csv_files = sorted(INPUT_FOLDER.glob("*.csv"))

    logging.info("Starting batch processing.")
    logging.info("Found %s CSV files.", len(csv_files))

    results = []

    for csv_path in csv_files:
        try:
            result = process_one(csv_path)
            results.append(result)

        except Exception as error:
            logging.exception("FAILED: %s", csv_path.name)

            results.append(
                {
                    "file": csv_path.name,
                    "status": "failed",
                    "points": None,
                }
            )

    summary = pd.DataFrame(
        results,
        columns=["file", "status", "points"],
    )

    summary["points"] = summary["points"].astype("Int64")
    summary.to_csv(SUMMARY_FILE, index=False)

    elapsed = time.time() - start_time

    logging.info("Batch processing completed.")
    logging.info("Summary saved to %s", SUMMARY_FILE)
    logging.info("Elapsed time: %.2f seconds", elapsed)

    print("\nBATCH PROCESSING SUMMARY")
    print(summary.to_string(index=False))


if __name__ == "__main__":
    main()

