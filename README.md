# Garatu Ward Health Facility Accessibility

This project uses GIS and spatial analysis to identify which parts of Garatu Ward, Bosso Local Government Area, Niger State, are within 5 km of health facilities and which parts are outside the 5 km coverage.

**GeoDev Lab Africa, Cohort One.** Shamsudeen Mohammed

---

## The question

> which part of Garatu Ward, Bosso LGA, Niger State, falls within 5 km of a health facility, and which areas fall outside this 5 km accessibility zone?

## What's in here

```text
Garatu-Ward-Health-Facility-Accessibility/

geodev-lab-project/
├── docs/
│   ├── 01-project-brief.md       Week 1
│   ├── 02-data-notes.md          Week 2
│   ├── 03-data-preparation.md    Week 3
│   └── 04-month-1-summary.md     Week 4
├── data/
│   ├── raw/
│   │   ├── dem.tif
│   │   ├── garatu_dem.tif
│   │   ├── garatu_dem.tif.aux.xml
│   │   ├── garatu_health_facilities.csv
│   │   ├── garatu_ward.csv
│   │   ├── health_facilities.csv
│   │   ├── ward_population.csv
│   │   ├── garatu_rasters_batch/
│   │   │   ├── broken_test.tif
│   │   │   ├── garatu_dem_crs_corrected.tif
│   │   │   ├── Landsat_QA_PIXEL.TIF
│   │   │   ├── Landsat_SR_B4.TIF
│   │   │   └── Landsat_SR_B5.TIF
│   │   ├── landsat/
│   │   │   ├── Landsat_QA_PIXEL.TIF
│   │   │   ├── Landsat_SR_B4.TIF
│   │   │   ├── Landsat_SR_B5.TIF
│   │   │   ├── LC09_L2SP_191055_20260115_20260117_02_T1_SR_B4.TIF
│   │   │   └── LC09_L2SP_191055_20260115_20260117_02_T1_SR_B5.TIF
│   │   └── lga_facilities/
│   │       ├── akinyele.csv
│   │       ├── egbeda.csv
│   │       ├── ibadan_north.csv
│   │       ├── ibadan_north_east.csv
│   │       ├── ibadan_south_west.csv
│   │       └── ido.csv
│   │
│   └── processed/
│       ├── dem_ibadan_north.tif
│       ├── dem_wgs84.tif
│       ├── facilities.gpkg
│       ├── garatu_coverage_analysis.gpkg
│       ├── garatu_dem_clipped.tif
│       ├── garatu_dem_crs_corrected.tif
│       ├── garatu_facilities.gpkg
│       ├── garatu_facilities_raster_values.gpkg
│       ├── garatu_facilities_with_ward.gpkg
│       ├── garatu_facility_counts.gpkg
│       ├── garatu_ndvi.tif
│       ├── garatu_raster_statistics.csv
│       ├── garatu_roads.gpkg
│       ├── garatu_ward.gpkg
│       ├── garatu_ward_validated.gpkg
│       ├── ndvi.tif
│       ├── roads.gpkg
│       ├── wards.gpkg
│       ├── week10_outputs.gpkg
│       ├── garatu_clipped_rasters/
│       │   ├── garatu_dem_crs_corrected_clipped.tif
│       │   ├── Landsat_QA_PIXEL_clipped.tif
│       │   ├── Landsat_SR_B4_clipped.tif
│       │   └── Landsat_SR_B5_clipped.tif
│       │
│       └── lga_points/
│           ├── akinyele.gpkg
│           ├── egbeda.gpkg
│           ├── ibadan_north.gpkg
│           ├── ibadan_north_east.gpkg
│           ├── ibadan_south_west.gpkg
│           └── ido.gpkg
│
├── month-03/
│   ├── week-10/
│   │   ├── README.md
│   │   ├── explore_pandas.py
│   │   ├── filter_sort.py
│   │   ├── explore_layer.py
│   │   ├── geom_props.py
│   │   ├── csv_to_points.py
│   │   ├── join_population.py
│   │   ├── make_map.py
│   │   ├── save_outputs.py
│   │   ├── facilities_map.png
│   │   ├── my_explore.py
│   │   ├── my_points.py
│   │   ├── my_join.py
│   │   ├── my_map.py
│   │   └── my_map.png
│   │
│   ├── week-11/
│   │   ├── area_wrong_and_right.py
│   │   ├── set_vs_to.py
│   │   ├── one_point.py
│   │   ├── spatial_ops.py
│   │   ├── coverage_gap.py
│   │   ├── nearest.py
│   │   ├── clip_dissolve.py
│   │   ├── my_crs.py
│   │   ├── my_count.py
│   │   ├── my_validity.py
│   │   ├── my_reach.py
│   │   ├── garatu_coverage_map.png
│   │   ├── README.md
│   │   └── fix_geometry.py
│   │
│   ├── week-12/
│   │   ├── 01_inspect_data.py
│   │   ├── 02_clip_dem.py
│   │   ├── 03_calculate_ndvi.py
│   │   ├── 04_zonal_statistics.py
│   │   ├── 05_sample_facilities.py
│   │   ├── 06_plot_rasters.py
│   │   ├── check_raster_alignment.py
│   │   ├── clip_raster.py
│   │   ├── garatu_elevation_map.png
│   │   ├── garatu_ndvi_map.png
│   │   ├── inspect_raster.py
│   │   ├── ndvi.py
│   │   ├── ndvi_map.png
│   │   ├── pixel_coords.py
│   │   ├── plot_raster.py
│   │   ├── README.md
│   │   ├── read_values.py
│   │   ├── reproject_raster.py
│   │   ├── sample_points.py
│   │   └── zonal_stats.py
│   │
│   ├── week-13/
│   │   ├── batch_clip.log
│   │   ├── batch_clip.py
│   │   ├── batch_clip_summary.csv
│   │   ├── batch_convert.py
│   │   ├── batch_run.log
│   │   ├── batch_summary.csv
│   │   ├── inspect_rasters.py
│   │   ├── paths_demo.py
│   │   ├── README.md
│   │   └── verify_clipped_rasters.py
│   │
│   └── week-14/
│       ├── inspect_inputs.py
│       ├── ward_tools.py
│       ├── pipeline.py
│       ├── README.md
│       └── outputs/
│           ├── garatu_pipeline_results.gpkg
│           ├── garatu_pipeline_results.csv
│           ├── garatu_pipeline_map.png
│           └── pipeline.log
│
├── screenshots/
│   ├── week5.png
│   ├── week6.png
│   ├── week7_01.png
│   ├── week7_02.png
│   ├── week7_03.png
│   ├── week7_04.png
│   ├── week8.png
│   └── week9.png
├── src/
│   └── geodev_lab_project/
│       └── __init__.py
├── .gitignore
├── analyse.py
├── check.py
├── garatu_health_facilities.csv
├── hello.py
├── inspect_data.py
├── pyproject.toml
├── README.md
├── summary.py
├── uv.lock
└── wards.csv

├── scripts/

└── requirements.txt
```

## Progress

- [x] Week 1, project brief with a source link for every dataset
- [x] Week 2, data downloaded, opened and described
- [x] Week 3, reprojected, clipped and quality checked
- [x] Week 4, first spatial analysis, checked four ways

---

## Month 1 Summary

This month, I gained practical experience in using QGIS to analyze health facility accessibility in Garatu Ward, Bosso LGA. I learned how to prepare spatial datasets, work with coordinate reference systems, and perform 5 km buffer analysis. One important lesson was understanding how overlapping buffers can be dissolved to show overall coverage more clearly. This project strengthened my understanding of GIS workflows and how spatial analysis can help investigate real world problems.

## Month 1 completed

---

## Month 2: development environment and early Python

- [x] Week 5, set up Python, VS Code and the terminal; hello.py runs
- [x] Week 6, environments and project setup configured with uv
- [x] Week 7, core Python fundamentals and the six ideas implemented
- [X] Week 8, data files loaded, parsed, and inspected with Python
- [X] Week 9, code consolidation, refactoring, and capstone summary report

---

## Month 2 reflection

This month, I learned how to use Python to read, inspect, and analyse data from CSV files. The idea that finally became clearer to me was how functions help organise code into smaller sections, making it easier to understand and reuse. I am still working on becoming more confident with dictionaries, loops, and handling missing or incorrect data. My capstone helped me understand my Month 1 GIS dataset better by summarising its latitude and longitude values and showing the range and number of records in each column.

## Month 2 completed

---

## Month 03 - Geospatial Python And Automation

- [x] Week 10: GeoPandas, layers as tables
- [x] Week 11: Coordinate reference systems and spatial operations
- [x] Week 12: Rasters with Rasterio
- [x] Week 13: Batch processing and automation
- [x] Week 14: Build week, your analysis pipeline 

---

## Month 3 Reflection

This month, I learned how to use Python for geospatial analysis and automation. I gained practical experience working with vector and raster data, coordinate reference systems, spatial joins, buffering, and batch processing. One important thing I learned was how to organise code into reusable functions and combine different analysis steps into one automated pipeline. My independent project focused on health facility accessibility in Garatu Ward, where I analysed health facility locations, road networks, elevation and vegetation data. This helped me understand how Python can be used to solve real world geographical problems and produce reproducible GIS results.

## Month 3 completed

---
For complete project details, see **[Project Brief](docs/01-project-brief.md)**
