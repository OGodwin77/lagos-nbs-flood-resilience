"""
Persistent Core Mangrove Overlay by Local Government Area (LGA), Lagos State
Manuscript: Assessing the Integration of Nature-Based Solutions into Urban Flood Resilience Planning in Lagos Metropolis, Nigeria
CRS: WGS 84 (EPSG:4326)
"""

import json
import math
import numpy as np
from matplotlib.image import imread

# Study area latitude bounds and cosine scaling factor
LAT_MIN = 6.15
LAT_MAX = 6.80
COS_SCALE_LAT = 6.4  # degrees North
EARTH_RADIUS_KM = 6371.0088


def point_in_polygon(lon, lat, polygon):
    """Even-odd point-in-polygon test for a single ring [(lon, lat), ...]."""
    inside = False
    n = len(polygon)
    j = n - 1
    for i in range(n):
        xi, yi = polygon[i]
        xj, yj = polygon[j]
        if ((yi > lat) != (yj > lat)) and (
            lon < (xj - xi) * (lat - yi) / ((yj - yi) + 1e-15) + xi
        ):
            inside = not inside
        j = i
    return inside


def cell_area_km2(dlon_deg, dlat_deg, ref_lat_deg=COS_SCALE_LAT):
    """Compute grid cell area (km^2) scaled by cos(6.4° N) in WGS 84."""
    deg_to_rad = math.pi / 180.0
    dy_km = EARTH_RADIUS_KM * (dlat_deg * deg_to_rad)
    dx_km = EARTH_RADIUS_KM * (dlon_deg * deg_to_rad) * math.cos(ref_lat_deg * deg_to_rad)
    return abs(dx_km * dy_km)


def load_lga_polygons(geojson_path):
    """Load OCHA Admin-2 LGA boundaries (WGS 84 / EPSG:4326) filtered to Lagos State."""
    with open(geojson_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    lgas = {}
    for feature in data["features"]:
        props = feature["properties"]
        state_name = props.get("ADM1_EN", "")
        if "Lagos" not in state_name:
            continue
        lga_name = props.get("ADM2_EN", "Unknown")
        geom = feature["geometry"]
        rings = []
        if geom["type"] == "Polygon":
            rings.append(geom["coordinates"][0])
        elif geom["type"] == "MultiPolygon":
            for poly in geom["coordinates"]:
                rings.append(poly[0])
        lgas[lga_name] = rings
    return lgas


def process_gmw_tile(tif_path, lon_west, lat_north, dlon, dlat, lgas, results_km2):
    """Decode non-zero persistent core mangrove cells (1985-2025) and assign to LGAs."""
    arr = imread(tif_path)
    nrows, ncols = arr.shape[:2]
    area_per_cell = cell_area_km2(dlon, dlat)

    # Row indices covering 6.15° N to 6.80° N
    row_start = max(0, int((lat_north - LAT_MAX) / abs(dlat)))
    row_end = min(nrows, int((lat_north - LAT_MIN) / abs(dlat)) + 1)

    sub = arr[row_start:row_end, :]
    nz_rows, nz_cols = np.nonzero(sub)

    for r_off, c in zip(nz_rows, nz_cols):
        r = row_start + r_off
        cell_lat = lat_north - (r + 0.5) * abs(dlat)
        cell_lon = lon_west + (c + 0.5) * abs(dlon)

        for lga_name, rings in lgas.items():
            if any(point_in_polygon(cell_lon, cell_lat, ring) for ring in rings):
                results_km2[lga_name] = results_km2.get(lga_name, 0.0) + area_per_cell
                break


if __name__ == "__main__":
    # Input file paths (OCHA COD Admin-2 GeoJSON and GMW v4.1.12 30m mng_inter GeoTIFFs)
    OCHA_GEOJSON = "data/nga_admbnda_adm2_osgof_20190417.geojson"
    GMW_TILES = [
        ("data/GMW_v4112_N07E002_mng_inter.tif", 2.0, 7.0),
        ("data/GMW_v4112_N07E003_mng_inter.tif", 3.0, 7.0),
        ("data/GMW_v4112_N07E004_mng_inter.tif", 4.0, 7.0),
    ]

    # GMW v4.1.12 30m grid spacing (~0.0002777778 degrees)
    DLON = 1.0 / 3600.0
    DLAT = 1.0 / 3600.0

    lagos_lgas = load_lga_polygons(OCHA_GEOJSON)
    mangrove_area_km2 = {name: 0.0 for name in lagos_lgas}

    for tile_path, west, north in GMW_TILES:
        process_gmw_tile(tile_path, west, north, DLON, DLAT, lagos_lgas, mangrove_area_km2)

    print("LGA,Persistent_Core_Mangrove_km2")
    for lga, area in sorted(mangrove_area_km2.items(), key=lambda x: x[1], reverse=True):
        print(f"{lga},{area:.2f}")

