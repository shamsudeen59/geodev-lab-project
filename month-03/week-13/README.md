# Week 13: Batch Processing and Automation

## Overview

This week focused on automating repetitive geospatial processing tasks with Python. The practical work covered folder and file handling with `pathlib`, reusable functions, batch processing, error handling, logging, output management, and processing summaries.

## Part 1: Guided Practical — Batch CSV to Point Conversion

### Objective

Batch-process the six Ibadan LGA facility CSV files, convert their coordinate records into point GeoPackages, and record the outcome of each file.

### Input data

Folder: `data/raw/lga_facilities/`

The six input files were:

- `akinyele.csv`
- `egbeda.csv`
- `ibadan_north.csv`
- `ibadan_north_east.csv`
- `ibadan_south_west.csv`
- `ido.csv`

### Processing

The guided practical used:

- `paths_demo.py` to inspect the input folder and prepare the output directory.
- `batch_convert.py` to read each CSV, standardise differing column names, create point geometries from longitude and latitude, and reproject the points to EPSG:32631.
- Per-file exception handling so that a problem with one CSV would not stop the remaining files.
- Logging and a CSV summary to record processing results.
- `OVERWRITE = False` to skip GeoPackages that already exist.

The Egbeda CSV used `facility`, `lat`, and `lon` rather than the column names used by the other files. These fields were standardised in the script before conversion.

### Outputs

GeoPackages were written to:

`data/processed/lga_points/`

The batch summary and log were saved in:

- `month-03/week-13/batch_summary.csv`
- `month-03/week-13/batch_run.log`

The guided workflow was run more than once to test that existing outputs were skipped when overwriting was disabled.

## Part 2: Independent Challenge — Batch Clipping of Garatu Raster Data

### Objective

Create a reusable Python workflow that discovers raster files in an input folder and clips each raster to the Garatu Ward boundary. The workflow also records failures, logs processing activity, and skips existing outputs unless overwriting is enabled.

### Study area and input data

Study area: Garatu Ward, Bosso LGA, Niger State, Nigeria.

Boundary:

- `data/processed/garatu_ward.gpkg`
- Layer: `garatu_ward`

Raster input folder:

`data/raw/garatu_rasters_batch/`

The four valid input rasters were:

- `garatu_dem_crs_corrected.tif`
- `Landsat_QA_PIXEL.TIF`
- `Landsat_SR_B4.TIF`
- `Landsat_SR_B5.TIF`

The corrected DEM uses EPSG:4326. The three Landsat rasters use EPSG:32632. The script reprojects the Garatu Ward boundary to the CRS of each raster before clipping; it does not assign a new CRS to the source rasters.

A deliberately invalid file, `broken_test.tif`, was added to test error handling.

### Processing

The independent workflow used:

- `inspect_rasters.py` to inspect raster CRS, bounds, resolution, dimensions, band count, and NoData values.
- `batch_clip.py` to discover and process the raster files.
- Per-file exception handling to record an invalid raster and continue processing the remaining files.
- Logging to the terminal and a log file.
- A CSV summary of each file's processing status.
- `OVERWRITE = False` to skip outputs that already exist.
- `verify_clipped_rasters.py` to check the clipped outputs and confirm that no valid pixels remained outside the Garatu Ward boundary.

### Outputs

Clipped rasters were saved to:

`data/processed/garatu_clipped_rasters/`

The four outputs were:

- `garatu_dem_crs_corrected_clipped.tif`
- `Landsat_QA_PIXEL_clipped.tif`
- `Landsat_SR_B4_clipped.tif`
- `Landsat_SR_B5_clipped.tif`

The batch summary and log were saved as:

- `month-03/week-13/batch_clip_summary.csv`
- `month-03/week-13/batch_clip.log`

### Verification results

All four clipped rasters passed verification.

| Output raster | CRS | Dimensions | Valid pixels outside ward | Result |
|---|---|---:|---:|---|
| Garatu DEM | EPSG:4326 | 772 × 781 | 0 | Passed |
| Landsat QA_PIXEL | EPSG:32632 | 792 × 800 | 0 | Passed |
| Landsat SR B4 | EPSG:32632 | 792 × 800 | 0 | Passed |
| Landsat SR B5 | EPSG:32632 | 792 × 800 | 0 | Passed |

The deliberately broken raster was recorded as `failed`, while the four valid rasters were processed successfully. On the second run, the four existing outputs were skipped as expected.

## Skills Practised

- Python functions, parameters, return values, and docstrings
- `pathlib` for folder and file management
- Sorted batch iteration with `glob`
- GeoPandas and Rasterio workflows
- Coordinate reference system transformations
- Raster clipping and masking
- Per-file exception handling
- Logging and CSV summaries
- Idempotent processing and overwrite controls
- Output verification

## Run Commands

Run these commands from the project root.

```powershell
uv run python month-03/week-13/paths_demo.py
uv run python month-03/week-13/batch_convert.py
uv run python month-03/week-13/inspect_rasters.py
uv run python month-03/week-13/batch_clip.py
uv run python month-03/week-13/verify_clipped_rasters.py
```

## Conclusion

The Week 13 practicals demonstrated how to build repeatable batch-processing workflows for both tabular facility data and raster datasets. The guided workflow converted the LGA facility CSV files into point GeoPackages. The independent workflow clipped four Garatu raster datasets to the ward boundary, handled a deliberately broken input without stopping the batch, recorded processing results, and passed output verification.
