from pathlib import Path

import geopandas as gpd
import pandas as pd
import rasterio

ROOT = Path(__file__).resolve().parents[2]

print("\n========== GARATU WEEK 14 INPUT INSPECTION ==========\n")

# 1. Inspect CSV files
csv_files = [
    "data/raw/garatu_ward.csv",
    "data/raw/garatu_health_facilities.csv",
]

for relative_path in csv_files:
    path = ROOT / relative_path

    print(f"\n--- CSV: {relative_path} ---")

    if not path.exists():
        print("FILE NOT FOUND")
        continue

    try:
        table = pd.read_csv(path)

        print("Rows:", len(table))
        print("Columns:", list(table.columns))
        print("\nFirst five rows:")
        print(table.head().to_string(index=False))

    except Exception as error:
        print("ERROR:", error)


# 2. Inspect Garatu GeoPackages
gpkg_files = [
    "data/processed/garatu_ward.gpkg",
    "data/processed/garatu_facilities.gpkg",
    "data/processed/garatu_roads.gpkg",
]

for relative_path in gpkg_files:
    path = ROOT / relative_path

    print(f"\n--- GEOPACKAGE: {relative_path} ---")

    if not path.exists():
        print("FILE NOT FOUND")
        continue

    try:
        layers = gpd.list_layers(path)
        print("Layers:")
        print(layers.to_string(index=False))

        for layer_name in layers["name"]:
            gdf = gpd.read_file(path, layer=layer_name)

            print(f"\nLayer: {layer_name}")
            print("Features:", len(gdf))
            print("CRS:", gdf.crs)
            print("Geometry:", gdf.geometry.geom_type.unique())
            print("Columns:", list(gdf.columns))
            print("\nFirst five records:")
            print(gdf.head().to_string(index=False))

    except Exception as error:
        print("ERROR:", error)


# 3. Inspect Garatu raster files
raster_files = [
    "data/processed/garatu_dem_clipped.tif",
    "data/processed/garatu_ndvi.tif",
]

for relative_path in raster_files:
    path = ROOT / relative_path

    print(f"\n--- RASTER: {relative_path} ---")

    if not path.exists():
        print("FILE NOT FOUND")
        continue

    try:
        with rasterio.open(path) as src:
            print("CRS:", src.crs)
            print("Dimensions:", src.width, "x", src.height)
            print("Bands:", src.count)
            print("Resolution:", src.res)
            print("NoData:", src.nodata)
            print("Bounds:", src.bounds)
            print("Data type:", src.dtypes)

    except Exception as error:
        print("ERROR:", error)


print("\n========== INSPECTION COMPLETE ==========\n")