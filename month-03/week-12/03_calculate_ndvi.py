
from pathlib import Path

import geopandas as gpd
import numpy as np
import rasterio
from rasterio.enums import Resampling
from rasterio.mask import mask
from rasterio.vrt import WarpedVRT
from rasterio.io import MemoryFile

ROOT = Path(__file__).resolve().parents[2]

red_path = ROOT / "data/raw/landsat/Landsat_SR_B4.TIF"
nir_path = ROOT / "data/raw/landsat/Landsat_SR_B5.TIF"
qa_path = ROOT / "data/raw/landsat/Landsat_QA_PIXEL.TIF"

ward_path = ROOT / "data/processed/garatu_ward.gpkg"

output_path = ROOT / "data/processed/garatu_ndvi.tif"

NODATA = -9999.0

# --------------------------------------------------
# STEP 1: LOAD GARATU WARD
# --------------------------------------------------

ward = gpd.read_file(
    ward_path,
    layer="garatu_ward"
)

if ward.empty or ward.crs is None:
    raise ValueError("Invalid Garatu Ward boundary.")

# --------------------------------------------------
# STEP 2: OPEN LANDSAT RASTERS
# --------------------------------------------------

with rasterio.open(red_path) as red_src, \
     rasterio.open(nir_path) as nir_src, \
     rasterio.open(qa_path) as qa_src:

    if red_src.crs is None:
        raise ValueError("Red band has no CRS.")

    if nir_src.crs is None or qa_src.crs is None:
        raise ValueError("NIR or QA raster has no CRS.")

    print("Red CRS:", red_src.crs)
    print("NIR CRS:", nir_src.crs)
    print("QA CRS:", qa_src.crs)

    # --------------------------------------------------
    # STEP 3: ALIGN NIR AND QA TO THE RED BAND GRID
    # --------------------------------------------------

    with WarpedVRT(
        nir_src,
        crs=red_src.crs,
        transform=red_src.transform,
        width=red_src.width,
        height=red_src.height,
        resampling=Resampling.bilinear
    ) as nir_aligned, \
         WarpedVRT(
             qa_src,
             crs=red_src.crs,
             transform=red_src.transform,
             width=red_src.width,
             height=red_src.height,
             resampling=Resampling.nearest
         ) as qa_aligned:

        red = red_src.read(1).astype("float32")
        nir = nir_aligned.read(1).astype("float32")
        qa = qa_aligned.read(1).astype("uint16")

        red_valid = red_src.read_masks(1) > 0
        nir_valid = nir_aligned.read_masks(1) > 0
        qa_valid = qa_aligned.read_masks(1) > 0

        # --------------------------------------------------
        # STEP 4: APPLY LANDSAT SURFACE REFLECTANCE SCALING
        # --------------------------------------------------

        red_reflectance = red * 0.0000275 - 0.2
        nir_reflectance = nir * 0.0000275 - 0.2

        # --------------------------------------------------
        # STEP 5: REMOVE CLOUD AND INVALID PIXELS
        # --------------------------------------------------

        # QA_PIXEL bits:
        # 0 = Fill
        # 1 = Dilated cloud
        # 2 = Cirrus
        # 3 = Cloud
        # 4 = Cloud shadow
        # 5 = Snow

        bad_pixel_bits = (
            (1 << 0)
            | (1 << 1)
            | (1 << 2)
            | (1 << 3)
            | (1 << 4)
            | (1 << 5)
        )

        clear_pixels = (qa & bad_pixel_bits) == 0

        denominator = nir_reflectance + red_reflectance

        valid = (
            red_valid
            & nir_valid
            & qa_valid
            & clear_pixels
            & (red > 0)
            & (nir > 0)
            & np.isfinite(denominator)
            & (np.abs(denominator) > 1e-6)
        )

        ndvi = np.full(
            red.shape,
            NODATA,
            dtype="float32"
        )

        ndvi_values = (
            nir_reflectance[valid] - red_reflectance[valid]
        ) / denominator[valid]

        ndvi[valid] = ndvi_values

        # Remove physically invalid NDVI values.
        valid_ndvi = (
            (ndvi >= -1.0)
            & (ndvi <= 1.0)
        )

        ndvi[~valid_ndvi] = NODATA

        # --------------------------------------------------
        # STEP 6: PREPARE NDVI RASTER
        # --------------------------------------------------

        profile = red_src.profile.copy()

        profile.update(
            driver="GTiff",
            dtype="float32",
            count=1,
            nodata=NODATA,
            compress="lzw"
        )

        # --------------------------------------------------
        # STEP 7: CLIP NDVI TO GARATU WARD
        # --------------------------------------------------

        ward_in_red_crs = ward.to_crs(red_src.crs)

        with MemoryFile() as memory_file:

            with memory_file.open(**profile) as temporary:

                temporary.write(ndvi, 1)

                clipped, clipped_transform = mask(
                    temporary,
                    ward_in_red_crs.geometry,
                    crop=True,
                    nodata=NODATA,
                    filled=True,
                    all_touched=False
                )

                output_profile = profile.copy()

                output_profile.update(
                    height=clipped.shape[1],
                    width=clipped.shape[2],
                    transform=clipped_transform
                )

                with rasterio.open(
                    output_path,
                    "w",
                    **output_profile
                ) as dst:

                    dst.write(clipped.astype("float32"))

# --------------------------------------------------
# STEP 8: VERIFY NDVI OUTPUT
# --------------------------------------------------

with rasterio.open(output_path) as result:

    values = result.read(1)
    valid_values = values[values != NODATA]

    print("\n========== NDVI VERIFICATION ==========")
    print("Output:", output_path)
    print("CRS:", result.crs)
    print("Dimensions:", result.width, "x", result.height)
    print("NoData:", result.nodata)

    if valid_values.size == 0:
        raise ValueError(
            "No valid NDVI pixels were produced. "
            "Check the imagery coverage and QA data."
        )

    print("Minimum NDVI:", float(valid_values.min()))
    print("Maximum NDVI:", float(valid_values.max()))
    print("Mean NDVI:", float(valid_values.mean()))
    print("Valid pixels:", valid_values.size)

print("\nSUCCESS: NDVI calculation completed.")
