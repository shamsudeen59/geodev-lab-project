
import geopandas as gpd
import rasterio

facilities = gpd.read_file(
    "data/processed/facilities.gpkg",
    layer="facilities"
)

with rasterio.open("data/raw/dem.tif") as src:

    facilities = facilities.to_crs(src.crs)

    coordinates = [
        (point.x, point.y)
        for point in facilities.geometry
    ]

    elevations = list(src.sample(coordinates, masked=True))

    facilities["elevation_m"] = [
        float(value[0]) if not value.mask[0] else None
        for value in elevations
    ]

print(facilities[["name", "elevation_m"]])
