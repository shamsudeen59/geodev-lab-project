# Month 3 – Week 12: Raster Analysis with Rasterio

## 1. Introduction

This practical focused on raster data processing and analysis using Python and Rasterio. It consisted of two parts: the guided practical provided in the course materials and an independent practical carried out using datasets for Garatu Ward, Bosso LGA, Niger State, Nigeria.

The exercises provided practical experience in inspecting raster data, working with satellite imagery, calculating NDVI, processing elevation data, extracting raster information, and visualising results.

## 2. Guided Practical

The guided practical followed the datasets and instructions provided in the GeoDev Lab Africa course materials.

The exercise used the provided Ibadan demonstration datasets, including:

- `dem.tif` – Digital Elevation Model.
- Landsat Collection 2 Level-2 imagery from the scene `LC09_L2SP_191055_20260115_20260117_02_T1`.

The guided exercises involved working with raster datasets in Python, processing raster information, and visualising the resulting data.

The practical also introduced the use of Rasterio for reading raster files and Matplotlib for displaying raster images.

One of the plotting exercises involved visualising the processed NDVI raster saved as:

`data/processed/ndvi.tif`

The guided practical helped establish the workflow and concepts applied in the independent challenge.

## 3. Independent Practical

### Project objective

The independent practical applied the raster processing techniques to Garatu Ward, Bosso LGA, Niger State, Nigeria.

The main tasks were to:

- Inspect the available raster and vector datasets.
- Correct the DEM spatial reference information.
- Clip the DEM to the study area.
- Calculate NDVI from Landsat imagery.
- Apply quality masking to exclude unwanted satellite pixels.
- Calculate zonal statistics.
- Extract elevation and NDVI values at health facility locations.
- Produce elevation and NDVI maps.

### 3.1 Datasets downloaded

The following raster datasets were downloaded for the independent practical:

| Filename | Description |
|---|---|
| `garatu_dem.tif` | Digital Elevation Model |
| `Landsat_SR_B4.TIF` | Landsat Red Surface Reflectance Band |
| `Landsat_SR_B5.TIF` | Landsat Near-Infrared Surface Reflectance Band |
| `Landsat_QA_PIXEL.TIF` | Landsat Pixel Quality Assessment Band |

The USGS download platform presented access difficulties during data acquisition, so alternative access was used to obtain the required datasets.

### 3.2 Existing vector datasets

The following vector datasets were used:

| Filename | Description |
|---|---|
| `garatu_ward.gpkg` | Garatu Ward boundary |
| `garatu_facilities.gpkg` | Health facility locations |
| `garatu_roads.gpkg` | Road network |
| `garatu_facilities_with_ward.gpkg` | Health facilities with ward information |

The ward boundary was used for raster clipping and spatial analysis, while the health facility dataset was used for raster value extraction.

### 3.3 Processing workflow

**Task 1: Raster and vector inspection**

The datasets were inspected to identify their coordinate reference systems, spatial bounds, dimensions, resolutions, geometry types, and NoData values.

Script: `01_inspect_data.py`

**Task 2: DEM CRS correction and clipping**

The original DEM was labelled EPSG:32632, although its coordinate values and resolution indicated geographic coordinates in degrees.

This caused the initial clipping operation to fail because the DEM and ward boundary were interpreted using incompatible coordinate systems.

The DEM's CRS metadata was corrected to EPSG:4326 without changing its pixel values or spatial transform. The ward boundary was transformed to the same CRS, and the DEM was successfully clipped to the study area.

Outputs:
- `garatu_dem_crs_corrected.tif`
- `garatu_dem_clipped.tif`

Script: `02_clip_dem.py`

**Task 3: NDVI calculation**

NDVI was calculated using the Red and Near-Infrared Landsat bands.

The formula used was:

NDVI = (NIR − Red) / (NIR + Red)

The Landsat surface reflectance scaling factors were applied, and the QA_PIXEL band was used to exclude fill, cloud, cirrus, cloud shadow, and snow pixels.

The resulting NDVI raster was clipped to the Garatu Ward boundary.

Output: `garatu_ndvi.tif`

Script: `03_calculate_ndvi.py`

**Task 4: Zonal statistics**

Zonal statistics were calculated for the elevation and NDVI rasters within Garatu Ward.

The statistics included minimum, maximum, mean, standard deviation, and valid pixel count.

Output: `garatu_raster_statistics.csv`

Script: `04_zonal_statistics.py`

**Task 5: Raster value extraction**

Elevation and NDVI values were extracted at the locations of the 16 health facilities.

The extracted values were added to the facility dataset as `elevation_m` and `ndvi` attributes.

Output: `garatu_facilities_raster_values.gpkg`

Script: `05_sample_facilities.py`

**Task 6: Raster visualisation**

The processed elevation and NDVI rasters were visualised using Matplotlib. The Garatu Ward boundary was overlaid on both maps.

Outputs:
- `garatu_elevation_map.png`
- `garatu_ndvi_map.png`

Script: `06_plot_rasters.py`

## 4. Challenges Encountered and Solutions

**1. Difficulty downloading raster data**

The USGS platform presented difficulties when accessing and downloading the required datasets.

*Solution:* Alternative access was used to obtain the required DEM and Landsat imagery.

**2. Incorrect DEM coordinate reference system**

The original DEM was labelled EPSG:32632, but its coordinate values and resolution indicated geographic coordinates in degrees. This caused the initial clipping operation to fail.

*Solution:* The DEM CRS metadata was corrected to EPSG:4326, and the ward boundary was transformed to match it. The clipping operation then completed successfully.

**3. Raster alignment for NDVI calculation**

The Red, Near-Infrared, and QA_PIXEL datasets needed to be aligned before the NDVI calculation.

*Solution:* The Red band was used as the reference grid. Rasterio's WarpedVRT was used to align the NIR and QA datasets, with nearest-neighbour resampling for the QA data.

## 5. Final Outputs

The independent practical produced the following files:

| Output filename | Description |
|---|---|
| `garatu_dem_crs_corrected.tif` | DEM with corrected CRS metadata |
| `garatu_dem_clipped.tif` | Clipped elevation raster |
| `garatu_ndvi.tif` | NDVI raster |
| `garatu_raster_statistics.csv` | Zonal statistics results |
| `garatu_facilities_raster_values.gpkg` | Health facility elevation and NDVI values |
| `garatu_elevation_map.png` | Elevation map |
| `garatu_ndvi_map.png` | NDVI map |

## 6. Skills and Knowledge Gained

Through the guided and independent practicals, I gained practical experience in:

- Reading and inspecting raster datasets with Rasterio.
- Understanding raster coordinate reference systems and spatial resolution.
- Correcting raster CRS metadata.
- Clipping and masking raster data.
- Processing Landsat satellite imagery.
- Calculating and interpreting NDVI.
- Applying QA_PIXEL masking.
- Performing zonal statistical analysis.
- Extracting raster values at point locations.
- Creating raster visualisations using Python.

## 7. Conclusion

The Month 3, Week 12 practical provided hands-on experience in raster data processing using Python.

The guided practical introduced the required concepts and workflow through the course-provided demonstration datasets, while the independent practical applied these techniques to real datasets for Garatu Ward.

The exercises strengthened my understanding of raster inspection, CRS handling, DEM processing, satellite image analysis, NDVI calculation, zonal statistics, raster sampling, and visualisation.

Overall, both practicals improved my ability to work with raster datasets and apply Python-based geospatial analysis to real-world geographical problems.

---

**Training:** GeoDev Lab Africa  
**Module:** Month 3 – Week 12  
**Topic:** Raster Analysis with Rasterio  
**Practical Components:** Guided Practical and Independent Practical