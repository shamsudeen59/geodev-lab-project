
from pathlib import Path

import geopandas as gpd
import numpy as np
import rasterio
from rasterio.mask import mask
from shapely.geometry import mapping
from shapely.ops import unary_union


def clean_name(value):
    """Standardise names before joining tables."""
    if value is None:
        return ""
    return " ".join(str(value).strip().lower().split())


def load_layer(path, layer=None):
    """Load a vector dataset and confirm it has a CRS."""
    path = Path(path)

    if not path.exists():
        raise FileNotFoundError(f"Dataset not found: {path}")

    data = gpd.read_file(path, layer=layer)

    if data.crs is None:
        raise ValueError(f"Dataset has no CRS: {path}")

    if data.empty:
        raise ValueError(f"Dataset contains no features: {path}")

    return data


def prepare_layers(wards, facilities, roads, working_crs):
    """Reproject all vector layers into the analysis CRS."""
    wards = wards.to_crs(working_crs)
    facilities = facilities.to_crs(working_crs)
    roads = roads.to_crs(working_crs)

    wards = wards[wards.geometry.notna()].copy()
    facilities = facilities[facilities.geometry.notna()].copy()
    roads = roads[roads.geometry.notna()].copy()

    wards["geometry"] = wards.geometry.make_valid()

    return wards, facilities, roads


def count_points(wards, facilities):
    """Count facilities intersecting each ward polygon."""
    if "unique_id" in facilities.columns:
        id_column = "unique_id"
    else:
        facilities = facilities.copy()
        facilities["facility_id"] = facilities.index.astype(str)
        id_column = "facility_id"

    joined = gpd.sjoin(
        facilities[[id_column, "geometry"]],
        wards[["ward", "geometry"]],
        how="left",
        predicate="intersects"
    )

    counts = (
        joined.dropna(subset=["ward"])
        .groupby("ward")[id_column]
        .nunique()
        .to_dict()
    )

    return wards["ward"].map(counts).fillna(0).astype(int)


def nearest_facility_km(wards, facilities):
    """Measure representative-point distance to the nearest facility."""
    if facilities.empty:
        return [np.nan] * len(wards)

    distances = []

    for geometry in wards.geometry:
        representative_point = geometry.representative_point()

        nearest_distance = min(
            representative_point.distance(point)
            for point in facilities.geometry
        )

        distances.append(nearest_distance / 1000)

    return distances


def facility_coverage_percent(wards, facilities, reach_m):
    """Calculate the percentage of each ward covered by facility buffers."""
    if facilities.empty:
        return [0.0] * len(wards)

    buffers = facilities.geometry.buffer(reach_m)
    buffer_union = unary_union(list(buffers))

    percentages = []

    for geometry in wards.geometry:
        covered_area = geometry.intersection(buffer_union).area
        total_area = geometry.area

        percentage = (
            (covered_area / total_area) * 100
            if total_area > 0 else np.nan
        )

        percentages.append(percentage)

    return percentages


def road_length_km(wards, roads):
    """Calculate the total road length inside each ward."""
    lengths = []

    for boundary in wards.geometry:
        clipped_roads = roads.geometry.intersection(boundary)
        total_length = clipped_roads.length.sum()
        lengths.append(total_length / 1000)

    return lengths


def zonal_mean(raster_path, polygon, polygon_crs):
    """Calculate the mean valid raster value inside a polygon."""
    with rasterio.open(raster_path) as src:
        polygon_projected = gpd.GeoSeries(
            [polygon],
            crs=polygon_crs
        ).to_crs(src.crs).iloc[0]

        clipped, _ = mask(
            src,
            [mapping(polygon_projected)],
            crop=True,
            filled=False
        )

        values = clipped[0].compressed()
        values = values[np.isfinite(values)]

        if len(values) == 0:
            return np.nan

        return float(values.mean())
