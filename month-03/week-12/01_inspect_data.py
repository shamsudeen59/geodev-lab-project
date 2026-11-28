
from pathlib import Path
import rasterio
import geopandas as gpd

root = Path(__file__).resolve().parents[2]

raster_files = {
    "DEM": root / "data/raw/garatu_dem.tif",
    "Red band": root / "data/raw/landsat/Landsat_SR_B4.TIF",
    "NIR band": root / "data/raw/landsat/Landsat_SR_B5.TIF",
    "QA_PIXEL": root / "data/raw/landsat/Landsat_QA_PIXEL.TIF",
}

for name, path in raster_files.items():
    print(f"\n--- {name} ---")
    print("File exists:", path.exists())

    if path.exists():
        with rasterio.open(path) as src:
            print("CRS:", src.crs)
            print("Width:", src.width)
            print("Height:", src.height)
            print("Bands:", src.count)
            print("Data type:", src.dtypes)
            print("Resolution:", src.res)
            print("NoData:", src.nodata)
            print("Bounds:", src.bounds)

ward_path = root / "data/processed/garatu_ward.gpkg"
facilities_path = root / "data/processed/garatu_facilities.gpkg"

print("\n--- Garatu ward ---")
ward = gpd.read_file(ward_path, layer="garatu_ward")
print("CRS:", ward.crs)
print("Features:", len(ward))

print("\n--- Garatu health facilities ---")
facilities = gpd.read_file(
    facilities_path,
    layer="garatu_facilities"
)
print("CRS:", facilities.crs)
print("Features:", len(facilities))
