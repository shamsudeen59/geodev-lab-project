
import rasterio

with rasterio.open("data/raw/dem.tif") as src:
    raw = src.read(1)
    masked = src.read(1, masked=True)

    print("Array shape:", raw.shape)
    print("Raw minimum:", raw.min())
    print("Masked minimum:", masked.min())
    print("Masked maximum:", masked.max())
    print("Masked mean:", masked.mean())
    print("NoData cells:", masked.mask.sum())
