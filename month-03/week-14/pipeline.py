
from pathlib import Path
import logging

import geopandas as gpd
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

from ward_tools import (
    clean_name,
    load_layer,
    prepare_layers,
    count_points,
    nearest_facility_km,
    facility_coverage_percent,
    road_length_km,
    zonal_mean,
)


# ============================================================
# 1. SETTINGS
# ============================================================

ROOT = Path(__file__).resolve().parents[2]

WARD_FILE = ROOT / "data/processed/garatu_ward.gpkg"
WARD_LAYER = "garatu_ward"

FACILITIES_FILE = ROOT / "data/processed/garatu_facilities.gpkg"
FACILITIES_LAYER = "garatu_facilities"

ROADS_FILE = ROOT / "data/processed/garatu_roads.gpkg"
ROADS_LAYER = "garatu_highways32"

WARD_TABLE = ROOT / "data/raw/garatu_ward.csv"

DEM_FILE = ROOT / "data/processed/garatu_dem_clipped.tif"
NDVI_FILE = ROOT / "data/processed/garatu_ndvi.tif"

WORKING_CRS = "EPSG:32632"
REACH_M = 5000

OUT_DIR = ROOT / "month-03/week-14/outputs"

GPKG_OUTPUT = OUT_DIR / "garatu_pipeline_results.gpkg"
CSV_OUTPUT = OUT_DIR / "garatu_pipeline_results.csv"
MAP_OUTPUT = OUT_DIR / "garatu_pipeline_map.png"
LOG_OUTPUT = OUT_DIR / "pipeline.log"


# ============================================================
# 2. LOGGING
# ============================================================

def setup_logging():
    """Configure a fresh pipeline log for each run."""
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    logger = logging.getLogger()
    logger.setLevel(logging.INFO)

    for handler in logger.handlers[:]:
        handler.close()
        logger.removeHandler(handler)

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(message)s"
    )

    file_handler = logging.FileHandler(
        LOG_OUTPUT,
        mode="w",
        encoding="utf-8"
    )

    console_handler = logging.StreamHandler()

    file_handler.setFormatter(formatter)
    console_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)


# ============================================================
# 3. LOAD
# ============================================================

def load():
    """Load the Garatu boundary, facilities, roads and ward table."""
    logging.info("STAGE 1: LOADING INPUT DATA")

    wards = load_layer(WARD_FILE, WARD_LAYER)

    facilities = load_layer(
        FACILITIES_FILE,
        FACILITIES_LAYER
    )

    roads = load_layer(
        ROADS_FILE,
        ROADS_LAYER
    )

    if not WARD_TABLE.exists():
        raise FileNotFoundError(
            f"Ward attribute table not found: {WARD_TABLE}"
        )

    ward_table = pd.read_csv(WARD_TABLE)

    required_columns = {"ward"}

    if not required_columns.issubset(ward_table.columns):
        raise ValueError(
            "The ward CSV must contain a 'ward' column."
        )

    if not DEM_FILE.exists():
        raise FileNotFoundError(f"DEM not found: {DEM_FILE}")

    if not NDVI_FILE.exists():
        raise FileNotFoundError(f"NDVI not found: {NDVI_FILE}")

    logging.info("Ward features: %s", len(wards))
    logging.info("Facility features: %s", len(facilities))
    logging.info("Road features: %s", len(roads))
    logging.info("Ward table rows: %s", len(ward_table))

    return wards, facilities, roads, ward_table


# ============================================================
# 4. PREPARE
# ============================================================

def prepare(wards, facilities, roads, ward_table):
    """Reproject the layers and join ward metadata by name."""
    logging.info("STAGE 2: PREPARING DATA")

    wards, facilities, roads = prepare_layers(
        wards,
        facilities,
        roads,
        WORKING_CRS
    )

    wards = wards.copy()
    ward_table = ward_table.copy()

    wards["ward_key"] = wards["ward"].apply(clean_name)
    ward_table["ward_key"] = ward_table["ward"].apply(clean_name)

    if ward_table["ward_key"].duplicated().any():
        raise ValueError(
            "The ward CSV contains duplicate ward names."
        )

    # Rename the table's ward field to avoid duplicate join columns.
    ward_table = ward_table.drop(columns=["ward"])

    wards = wards.merge(
        ward_table,
        on="ward_key",
        how="left",
        suffixes=("", "_table"),
        indicator=True,
        validate="one_to_one"
    )

    wards["ward_metadata_matched"] = (
        wards["_merge"] == "both"
    )

    wards = wards.drop(columns=["_merge", "ward_key"])

    logging.info("All vector layers prepared in %s", WORKING_CRS)

    return wards, facilities, roads


# ============================================================
# 5. ANALYSE
# ============================================================

def analyse(wards, facilities, roads):
    """Calculate accessibility, road and raster indicators."""
    logging.info("STAGE 3: RUNNING SPATIAL ANALYSIS")

    results = wards.copy()

    # Actual area calculated from projected geometry.
    results["calculated_area_sqkm"] = (
        results.geometry.area / 1_000_000
    )

    # Indicator 1: Facility count.
    results["facility_count"] = count_points(
        results,
        facilities
    )

    # Indicator 2: Facility density.
    results["facility_density_per_100_sqkm"] = (
        results["facility_count"]
        / results["calculated_area_sqkm"]
        * 100
    )

    # Indicator 3: Distance to nearest facility.
    results["nearest_facility_km"] = nearest_facility_km(
        results,
        facilities
    )

    # Indicator 4: Percentage covered by 5 km facility buffers.
    results["coverage_5km_percent"] = facility_coverage_percent(
        results,
        facilities,
        REACH_M
    )

    # Indicator 5: Total road length.
    results["road_length_km"] = road_length_km(
        results,
        roads
    )

    # Indicator 6: Mean elevation.
    results["mean_elevation_m"] = [
        zonal_mean(
            DEM_FILE,
            geometry,
            results.crs
        )
        for geometry in results.geometry
    ]

    # Indicator 7: Mean NDVI.
    results["mean_ndvi"] = [
        zonal_mean(
            NDVI_FILE,
            geometry,
            results.crs
        )
        for geometry in results.geometry
    ]

    logging.info("Spatial indicators calculated.")

    return results


# ============================================================
# 6. CHECK
# ============================================================

def check(results, facilities):
    """Check analysis outputs and log warnings for suspicious results."""
    logging.info("STAGE 4: CHECKING RESULTS")

    total_facilities = int(results["facility_count"].sum())

    if total_facilities != len(facilities):
        logging.warning(
            "Facility count inside the ward is %s, "
            "but the input contains %s facilities. "
            "Some facilities may be outside the ward boundary.",
            total_facilities,
            len(facilities)
        )
    else:
        logging.info(
            "Facility count check passed: %s facilities.",
            total_facilities
        )

    if not results["ward_metadata_matched"].all():
        logging.warning(
            "One or more ward names did not match the CSV table."
        )
    else:
        logging.info("Ward metadata join check passed.")

    if results["mean_elevation_m"].isna().any():
        logging.warning("Some ward elevation values are missing.")

    if results["mean_ndvi"].isna().any():
        logging.warning("Some ward NDVI values are missing.")

    coverage = results["coverage_5km_percent"]

    if ((coverage < 0) | (coverage > 100)).any():
        logging.warning("A facility coverage percentage is outside 0–100.")

    if (results["calculated_area_sqkm"] <= 0).any():
        logging.warning("A ward has zero or negative calculated area.")

    logging.info("Result checks completed.")


# ============================================================
# 7. EXPORT
# ============================================================

def export(results, facilities, roads):
    """Export the GeoPackage, CSV and map."""
    logging.info("STAGE 5: EXPORTING RESULTS")

    OUT_DIR.mkdir(parents=True, exist_ok=True)

    # Export spatial results.
    if GPKG_OUTPUT.exists():
        GPKG_OUTPUT.unlink()

    results.to_file(
        GPKG_OUTPUT,
        layer="garatu_pipeline_results",
        driver="GPKG"
    )

    # Export tabular results.
    results.drop(columns="geometry").to_csv(
        CSV_OUTPUT,
        index=False
    )

    # Create the map.
    fig, ax = plt.subplots(figsize=(10, 10))

    results.boundary.plot(
        ax=ax,
        color="black",
        linewidth=1.5
    )

    roads.plot(
        ax=ax,
        color="grey",
        linewidth=0.5
    )

    facilities.plot(
        ax=ax,
        color="red",
        markersize=18
    )

    legend_items = [
        Line2D(
            [0], [0],
            color="black",
            linewidth=1.5,
            label="Garatu Ward boundary"
        ),
        Line2D(
            [0], [0],
            color="grey",
            linewidth=1,
            label="Road network"
        ),
        Line2D(
            [0], [0],
            marker="o",
            color="red",
            linestyle="None",
            markersize=6,
            label="Health facilities"
        )
    ]

    ax.legend(handles=legend_items, loc="lower left")

    ax.set_title(
        "Health Facility Accessibility and Spatial Indicators\n"
        "Garatu Ward, Bosso LGA, Niger State"
    )

    ax.set_axis_off()

    plt.tight_layout()
    plt.savefig(MAP_OUTPUT, dpi=300, bbox_inches="tight")
    plt.close(fig)

    logging.info("GeoPackage saved: %s", GPKG_OUTPUT)
    logging.info("CSV saved: %s", CSV_OUTPUT)
    logging.info("Map saved: %s", MAP_OUTPUT)


# ============================================================
# 8. MAIN
# ============================================================

def main():
    """Run the complete Garatu analysis pipeline."""
    setup_logging()

    logging.info("GARATU WEEK 14 PIPELINE STARTED")
    logging.info("Analysis CRS: %s", WORKING_CRS)
    logging.info("Facility reach: %s metres", REACH_M)

    try:
        wards, facilities, roads, ward_table = load()

        wards, facilities, roads = prepare(
            wards,
            facilities,
            roads,
            ward_table
        )

        results = analyse(
            wards,
            facilities,
            roads
        )

        check(results, facilities)

        export(
            results,
            facilities,
            roads
        )

        logging.info("PIPELINE COMPLETED SUCCESSFULLY.")

    except Exception:
        logging.exception("PIPELINE FAILED.")
        raise


if __name__ == "__main__":
    main()
