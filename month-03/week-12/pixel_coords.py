
import rasterio

with rasterio.open("data/raw/dem.tif") as src:

    x, y = src.xy(0, 0)

    print("Top-left pixel centre:")
    print("X:", x)
    print("Y:", y)

    row, col = src.index(600000, 820000)

    print("\nPixel containing coordinate:")
    print("Row:", row)
    print("Column:", col)
