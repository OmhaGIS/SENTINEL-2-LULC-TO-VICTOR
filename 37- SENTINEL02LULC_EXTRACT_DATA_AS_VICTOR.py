import rioxarray
from geocube.vector import vectorize
import geopandas as gpd


""" Tool Parameters:  """
raster_path = r"D:\1- Projects\64- Lin Pst Agadir\01 Data\LULC2024.tif"
outputFolder_workspace = r"D:\1- Projects\64- Lin Pst Agadir"
basicFileName = "SENTINEL_LULC_VICTOR01"
victor_file_name = "SENTINEL_LULC_VICTOR_F"
excelFileName = "SENTINEL_LULC_STATISTICS"
crsid = 32629 # Your Coordinate System ID


"""Read the raster with rioxarray"""
raster = rioxarray.open_rasterio(raster_path, masked=True)

"""
Convert raster to polygon
   If it's a single-band raster, use the first band: raster[0] sentenel LULC has only one band !
"""
raster_data = raster[0].astype("float32")
gdf = vectorize(raster_data)

"""Save the result as a vector file (GeoPackage or Shapefile)"""
vectoriezed_shp = gdf.to_file(rf"{outputFolder_workspace}\{basicFileName}.shp")

df = gpd.read_file(rf"{outputFolder_workspace}\{basicFileName}.shp")
df["className"] = "NoData"

dic = {
1	: "Water",
2	: "Trees",
4	:"Flooded Vegetation",
5	:"Crops",
7	: "Built Area",
8	: "Bare Ground",
11	: "Rangeland",
}

# Search in feature and set the LU CLASS as text ----------------------------------
for key in dic:
        df.loc[df["_data"] == key, "className"] = dic.__getitem__(int(key))


# set the coordinate reference system
df = df.to_crs(32629)
# calculate the area
df["Area"] = round(df.area, 3)

# Delete NoData Rows
df=df[df["className"] != "NoData"]

# Save the shapefile
df.to_file(fr"{outputFolder_workspace}\{victor_file_name}.shp" )

# Dissolve the file and calculate the area then save the statistics to an excel file
df_dissolved = df.dissolve("className")
df_dissolved["Area_Meters"] = round(df_dissolved.area, 3)
df_dissolved.to_excel(fr"{outputFolder_workspace}\{excelFileName}.xlsx")

# Eng: Abderrahim Elomari @2025