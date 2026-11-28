
import numpy as np
import rasterio

red_path = (
    "data/raw/landsat/"
    "LC09_L2SP_191055_20260115_20260117_02_T1_SR_B4.TIF"
)

nir_path = (
    "data/raw/landsat/"
    "LC09_L2SP_191055_20260115_20260117_02_T1_SR_B5.TIF"
)

with rasterio.open(red_path) as red_src, rasterio.open(nir_path) as nir_src:

    red_raw = red_src.read(1, masked=True).astype("float32")
    nir_raw = nir_src.read(1, masked=True).astype("float32")

    red = red_raw * 0.0000275 - 0.2
    nir = nir_raw * 0.0000275 - 0.2

    denominator = nir + red

    invalid = (
        np.ma.getmaskarray(red_raw)
        | np.ma.getmaskarray(nir_raw)
        | (red_raw.data == 0)
        | (nir_raw.data == 0)
        | (denominator.data == 0)
    )

    ndvi_values = np.zeros(red.shape, dtype="float32")

    np.divide(
        nir.data - red.data,
        denominator.data,
        out=ndvi_values,
        where=~invalid,
    )

    ndvi = np.ma.array(ndvi_values, mask=invalid)

    print("NDVI minimum:", float(ndvi.min()))
    print("NDVI maximum:", float(ndvi.max()))
    print("NDVI mean:", float(ndvi.mean()))

    profile = red_src.profile.copy()

    profile.update(
        count=1,
        dtype="float32",
        nodata=-9999.0
    )

    with rasterio.open(
        "data/processed/ndvi.tif",
        "w",
        **profile
    ) as dst:

        dst.write(ndvi.filled(-9999.0), 1)

print("Saved data/processed/ndvi.tif")
