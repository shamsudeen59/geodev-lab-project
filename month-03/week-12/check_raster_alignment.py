
from pathlib import Path
import rasterio
import geopandas as gpd

ROOT = Path(__file__).resolve().parents[2]

dem_path = ROOT / "data/raw/garatu_dem.tif"
ward_path = ROOT / "data/processed/garatu_ward.gpkg"

print("\n========== DEM INFORMATION ==========")

with rasterio.open(dem_path) as src:
    print("DEM CRS:", src.crs)
    print("DEM bounds:", src.bounds)
    print("DEM dimensions:", src.width, "x", src.height)
    print("DEM resolution:", src.res)

    dem_crs = src.crs
    dem_bounds = src.bounds

print("\n========== GARATU WARD INFORMATION ==========")

ward = gpd.read_file(
    ward_path,
    layer="garatu_ward"
)

print("Ward CRS:", ward.crs)
print("Ward features:", len(ward))
print("Ward original bounds:", ward.total_bounds)

print("\n========== REPROJECTED WARD ==========")

if ward.crs is None or dem_crs is None:
    raise ValueError(
        "The ward or DEM has no CRS information."
    )

ward_reprojected = ward.to_crs(dem_crs)

print("Reprojected ward CRS:", ward_reprojected.crs)
print("Reprojected ward bounds:", ward_reprojected.total_bounds)

print("\n========== OVERLAP CHECK ==========")

left, bottom, right, top = dem_bounds
w_left, w_bottom, w_right, w_top = ward_reprojected.total_bounds

overlap = (
    left < w_right
    and right > w_left
    and bottom < w_top
    and top > w_bottom
)

print("Do DEM and ward bounding boxes overlap?", overlap)

print("\n========== DIAGNOSTIC COMPLETE ==========")
