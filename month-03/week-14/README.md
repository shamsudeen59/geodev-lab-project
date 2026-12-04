# Week 14: Garatu Ward Geospatial Analysis Pipeline

## Project Overview

This project develops a reproducible geospatial analysis pipeline for Garatu Ward, Bosso Local Government Area, Niger State, Nigeria.

The pipeline automates the process of loading, preparing, analysing, checking and exporting geospatial datasets using Python.

The main objective is to assess health facility accessibility and examine selected spatial characteristics of Garatu Ward using health facility locations, road networks, elevation data and Normalized Difference Vegetation Index (NDVI).

## The Analysis Question

How accessible are health facilities within Garatu Ward, and what do the road network, elevation and vegetation conditions reveal about the ward?

## Study Area

- **Ward:** Garatu
- **Local Government Area:** Bosso
- **State:** Niger State
- **Country:** Nigeria
- **Coordinate Reference System:** EPSG:32632 (WGS 84 / UTM Zone 32N)
- **Ward area:** Approximately 321 km², according to the supplied ward boundary attributes.

The analysis uses the Garatu Ward boundary as the study area. Since the boundary dataset contains one ward polygon, the results describe the ward as a whole rather than comparing multiple wards.

## Project Structure

```text
month-03/
└── week-14/
    ├── inspect_inputs.py
    ├── ward_tools.py
    ├── pipeline.py
    ├── README.md
    └── outputs/
        ├── garatu_pipeline_results.gpkg
        ├── garatu_pipeline_results.csv
        ├── garatu_pipeline_map.png
        └── pipeline.log
```

## Input Datasets

The pipeline uses the following datasets from the project's data directories.

| Dataset | File | Description |
|---|---|---|
| Ward boundary | `data/processed/garatu_ward.gpkg` | Garatu Ward polygon |
| Health facilities | `data/processed/garatu_facilities.gpkg` | Health facility point locations |
| Road network | `data/processed/garatu_roads.gpkg` | Road network within and around the study area |
| Ward attribute table | `data/raw/garatu_ward.csv` | Ward information used for the attribute join |
| Digital Elevation Model | `data/processed/garatu_dem_clipped.tif` | Elevation raster |
| NDVI raster | `data/processed/garatu_ndvi.tif` | Vegetation index raster |

The ward attribute table is joined to the boundary using the ward name field. The supplied table contains ward metadata; it does not provide population statistics.

## Pipeline Workflow

The pipeline is organised into five main stages.

### 1. Load

The pipeline loads the Garatu Ward boundary, health facility points, road network and ward attribute table. It also checks that the required DEM and NDVI raster files are available.

### 2. Prepare

The vector datasets are reprojected into EPSG:32632 for consistent spatial analysis.

The ward boundary and attribute table are matched using a cleaned ward-name field to support the attribute join.

### 3. Analyse

The pipeline calculates the following indicators:

| Indicator | Description |
|---|---|
| Facility count | Number of health facilities intersecting the ward boundary |
| Facility density | Number of facilities per 100 km² |
| Nearest facility distance | Distance from the ward's representative point to the nearest health facility |
| 5 km facility coverage | Percentage of the ward area covered by 5 km health facility buffers |
| Road length | Total road network length within the ward, measured in kilometres |
| Mean elevation | Average elevation value within the ward boundary |
| Mean NDVI | Average NDVI value within the ward boundary |

A 5,000-metre facility reach is used for the independent Garatu accessibility analysis.

### 4. Check

The pipeline performs checks on the analysis results, including:

- Comparing the number of facilities counted within the ward against the number of input facility records.
- Checking whether the ward-name attribute join was successful.
- Checking for missing elevation and NDVI statistics.
- Checking that facility coverage percentages fall between 0 and 100.
- Checking that calculated ward area is positive.

Warnings are written to the pipeline log if a check identifies a suspicious result.

### 5. Export

The pipeline exports the analysis results as a GeoPackage, CSV table and PNG map. It also records the execution process in a log file.

## Output Files

All outputs are saved in:

`month-03/week-14/outputs/`

| Output | Description |
|---|---|
| `garatu_pipeline_results.gpkg` | Spatial analysis results with the ward geometry |
| `garatu_pipeline_results.csv` | Tabular analysis results |
| `garatu_pipeline_map.png` | Map showing the ward boundary, road network and health facilities |
| `pipeline.log` | Pipeline execution record and validation messages |

## How to Run the Pipeline

### Requirements

The project uses Python and the geospatial libraries installed in the project's `uv` environment.

### Run Instructions

1. Open the repository in Visual Studio Code.
2. Open the terminal at the project root directory.
3. Ensure the required input datasets are available in their specified directories.
4. Run the following command:

```powershell
uv run python month-03/week-14/pipeline.py
```

The pipeline automatically executes all five stages and generates the output files.

No manual processing is required between the stages.

## Reproducibility

The pipeline is designed to be rerun using the same input datasets and settings.

To test reproducibility, remove the existing Week 14 output folder:

```powershell
Remove-Item -Recurse -Force month-03/week-14/outputs
```

Then rerun:

```powershell
uv run python month-03/week-14/pipeline.py
```

The pipeline recreates the output directory and generates the analysis results again.

## Limitations

- The ward boundary dataset contains one polygon. Therefore, the analysis represents Garatu Ward as a single study area and does not provide comparisons between smaller administrative units.
- The ward CSV contains administrative and spatial metadata, not population figures. Population-based accessibility analysis was therefore not included.
- The nearest-facility distance represents the distance from the ward's representative point to the nearest facility. It is not a road-network travel distance.
- The 5 km coverage indicator measures geometric buffer coverage, not actual travel time or road-network accessibility.
- The elevation raster's original source CRS should be confirmed from its source documentation. Its previously corrected CRS metadata should be treated as a limitation when interpreting elevation results.
- The analysis depends on the completeness and positional accuracy of the supplied health facility, road and raster datasets.

## Conclusion

The Week 14 project successfully brings the Garatu Ward geospatial datasets together in an automated Python analysis pipeline.

The workflow combines vector and raster analysis to produce health facility accessibility indicators, road network measurements, elevation statistics and vegetation information.

The pipeline provides a reproducible workflow that can be executed from the repository root with a single command. It also exports spatial and tabular results alongside a map and execution log for documentation and further analysis.

