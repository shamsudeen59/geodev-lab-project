
from pathlib import Path

import geopandas as gpd
import rasterio
from rasterio.mask import mask

ROOT = Path(__file__).resolve().parents[2]

# Input files
dem_path = ROOT / "data/raw/garatu_dem.tif"
ward_path = ROOT / "data/processed/garatu_ward.gpkg"

# Output files
corrected_dem_path = (
    ROOT / "data/processed/garatu_dem_crs_corrected.tif"
)

clipped_dem_path = (
    ROOT / "data/processed/garatu_dem_clipped.tif"
)

# --------------------------------------------------
# STEP 1: LOAD AND CHECK THE WARD
# --------------------------------------------------

ward = gpd.read_file(
    ward_path,
    layer="garatu_ward"
)

if ward.crs is None:
    raise ValueError("The ward boundary has no CRS.")

if ward.empty:
    raise ValueError("The ward boundary contains no features.")

# --------------------------------------------------
# STEP 2: CORRECT THE DEM CRS METADATA
# --------------------------------------------------

print("Reading original DEM...")

with rasterio.open(dem_path) as src:

    print("Original DEM CRS:", src.crs)
    print("Original DEM bounds:", src.bounds)
    print("Original DEM resolution:", src.res)

    # The raster coordinates are geographic degrees.
    # Correct the CRS metadata without changing pixels
    # or the affine transform.

    profile = src.profile.copy()
    profile.update(
        crs="EPSG:4326",
        driver="GTiff"
    )

    with rasterio.open(
        corrected_dem_path,
        "w",
        **profile
    ) as dst:

        for band in range(1, src.count + 1):
            dst.write(src.read(band), band)

print("\nCorrected DEM saved:")
print(corrected_dem_path)

# --------------------------------------------------
# STEP 3: REPROJECT WARD TO THE DEM CRS
# --------------------------------------------------

ward_geographic = ward.to_crs("EPSG:4326")

print("\nWard CRS after reprojection:")
print(ward_geographic.crs)

# --------------------------------------------------
# STEP 4: CHECK THAT THE DEM AND WARD OVERLAP
# --------------------------------------------------

with rasterio.open(corrected_dem_path) as src:

    dem_bounds = src.bounds
    ward_bounds = ward_geographic.total_bounds

    left, bottom, right, top = dem_bounds
    w_left, w_bottom, w_right, w_top = ward_bounds

    overlap = (
        left < w_right
        and right > w_left
        and bottom < w_top
        and top > w_bottom
    )

    print("\nDEM bounds:", dem_bounds)
    print("Ward bounds:", ward_bounds)
    print("Do they overlap?", overlap)

    if not overlap:
        raise ValueError(
            "The corrected DEM and ward boundary do not overlap."
        )

    # --------------------------------------------------
    # STEP 5: CLIP DEM TO GARATU WARD
    # --------------------------------------------------

    nodata_value = (
        src.nodata if src.nodata is not None else -9999
    )

    clipped_image, clipped_transform = mask(
        src,
        ward_geographic.geometry,
        crop=True,
        nodata=nodata_value,
        filled=True,
        all_touched=False
    )

    output_profile = src.profile.copy()

    output_profile.update(
        height=clipped_image.shape[1],
        width=clipped_image.shape[2],
        transform=clipped_transform,
        crs="EPSG:4326",
        nodata=nodata_value,
        compress="lzw"
    )

    with rasterio.open(
        clipped_dem_path,
        "w",
        **output_profile
    ) as dst:

        dst.write(clipped_image)

# --------------------------------------------------
# STEP 6: VERIFY OUTPUT
# --------------------------------------------------

with rasterio.open(clipped_dem_path) as result:

    print("\n========== CLIPPED DEM VERIFICATION ==========")
    print("CRS:", result.crs)
    print("Bounds:", result.bounds)
    print("Dimensions:", result.width, "x", result.height)
    print("Resolution:", result.res)
    print("NoData:", result.nodata)

print("\nSUCCESS: Garatu Ward DEM clipping completed.")
print("Output:", clipped_dem_path)
