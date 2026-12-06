# Assessing the Integration of Nature-Based Solutions into Urban Flood Resilience Planning in Lagos Metropolis, Nigeria

Supplementary spatial analysis script for the manuscript submitted to the *Journal of Geospatial Science and Technology*.

## Script Description
* **`lagos_nbs_spatial_overlay.py`**: Calculates persistent core mangrove extent (1985–2025) across the 20 Local Government Areas (LGAs) of Lagos State.

## Coordinate Reference System (CRS) & Spatial Harmonisation
* **Primary CRS:** WGS 84 (`EPSG:4326`)
* **Datasets:**
  * Global Mangrove Watch (GMW) v4.1.12 (`mng_inter` 30 m GeoTIFF intersect tiles: `N07E002`, `N07E003`, `N07E004`)
  * OCHA Common Operational Dataset Admin-2 boundaries for Nigeria (valid 17 April 2019)
* **Harmonisation & Area Calculation:** Non-zero mangrove cell centres within `6.15°–6.80° N` were assigned to Lagos State LGAs using an even-odd point-in-polygon test. Cell width was scaled by `cos(6.4° N)` to compute area in square kilometres.

## Requirements & Usage
Install the required Python libraries:
```bash
pip install numpy matplotlib
```

Run the script:
```bash
python lagos_nbs_spatial_overlay.py
```

## License
This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
