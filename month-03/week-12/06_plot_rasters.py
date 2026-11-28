
from pathlib import Path

import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
import rasterio

ROOT = Path(__file__).resolve().parents[2]

ward_path = ROOT / "data/processed/garatu_ward.gpkg"

rasters = [
    {
        "name": "Elevation",
        "path": ROOT / "data/processed/garatu_dem_clipped.tif",
        "output": ROOT / "month-03/week-12/garatu_elevation_map.png",
        "cmap": "terrain",
        "colorbar": "Elevation (metres)",
        "vmin": None,
        "vmax": None,
    },
    {
        "name": "NDVI",
        "path": ROOT / "data/processed/garatu_ndvi.tif",
        "output": ROOT / "month-03/week-12/garatu_ndvi_map.png",
        "cmap": "RdYlGn",
        "colorbar": "NDVI",
        "vmin": -1,
        "vmax": 1,
    },
]

# --------------------------------------------------
# STEP 1: LOAD WARD BOUNDARY
# --------------------------------------------------

ward = gpd.read_file(
    ward_path,
    layer="garatu_ward"
)

if ward.empty or ward.crs is None:
    raise ValueError("Invalid Garatu Ward boundary.")

# --------------------------------------------------
# STEP 2: CREATE MAPS
# --------------------------------------------------

for item in rasters:

    raster_path = item["path"]
    output_path = item["output"]

    if not raster_path.exists():
        raise FileNotFoundError(raster_path)

    print("\nCreating", item["name"], "map...")

    with rasterio.open(raster_path) as src:

        if src.crs is None:
            raise ValueError(
                f"{item['name']} raster has no CRS."
            )

        raster = src.read(1, masked=True)

        bounds = src.bounds

        ward_projected = ward.to_crs(src.crs)

        fig, ax = plt.subplots(figsize=(10, 9))

        image = ax.imshow(
            raster,
            extent=[
                bounds.left,
                bounds.right,
                bounds.bottom,
                bounds.top
            ],
            origin="upper",
            cmap=item["cmap"],
            vmin=item["vmin"],
            vmax=item["vmax"]
        )

        ward_projected.boundary.plot(
            ax=ax,
            color="black",
            linewidth=1.2
        )

        colorbar = fig.colorbar(
            image,
            ax=ax,
            shrink=0.75
        )

        colorbar.set_label(item["colorbar"])

        ax.set_title(
            f"Garatu Ward {item['name']} Map",
            fontsize=15,
            fontweight="bold"
        )

        ax.set_xlabel("Easting / Longitude")
        ax.set_ylabel("Northing / Latitude")

        ax.set_aspect("equal")

        ax.grid(
            linestyle="--",
            alpha=0.3
        )

        fig.tight_layout()

        fig.savefig(
            output_path,
            dpi=300,
            bbox_inches="tight"
        )

        plt.close(fig)

    print("Saved:", output_path)

print("\nSUCCESS: Both raster maps were created.")
