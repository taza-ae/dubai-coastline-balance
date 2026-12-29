# Mapping Dubai’s coastal grid

[Read the Taza Research study](https://taza.ae/research/satellite/dubai-coastline-balance/)

The figures compare the same 27,310,842 cells in the 2024 and 2026 maps. Each cell spans 10 × 10 metres in UTM zone 40N (EPSG:32640). North on the maps is grid north.

Orange marks a switch from sea to non-sea. Cyan marks the reverse. Sea represents water mapped as connected to the Gulf. Non-sea includes everything outside that mask, including isolated water bodies. A class change alone cannot establish how much land was reclaimed.

## Reading the figures

| File | What the numbers describe | How the map is drawn |
| --- | --- | --- |
| [Main map](../public/main.svg) · [PNG](../public/main.png) | Across the whole grid, 76,083 cells left the sea class and 76,042 entered it. The difference in non-sea totals was +41. | Full extent. A coloured halo makes narrow edges visible. |
| [Zone comparison](../public/detail.svg) · [PNG](../public/detail.png) | The 11 zones together recorded +33,807 non-sea cells. The remaining grid recorded −33,766. Both close-ups belong to the 11 zones. | Each view spans 12.5 × 12.5 km. Dashed lines trace the study zones. Outside each outline the background shows the 2024 classes. |
| [Social preview](../public/cover.png) | All three headline counts refer to the full grid. | A close-up of Palm Jebel Ali with the side edges faded. |

The SVGs contain lossless raster layers generated from the masks. Their text, labels, outlines and scale bars remain vector elements. No image server, script or external tile layer is needed to view them.

The main map extends a muted colour by up to three cells in each axis around a change. The social preview allows two cells. These extensions apply only to unchanged cells and stop where the two colours would overlap. The zone comparison uses no halo. All figures count the original cells before any styling. For measurement, use the source grids and tables.

## Rebuild

From the repository root, run the comparison first to create the three CSV tables in `public/`. Then build the graphics in a separate directory.

```sh
python compare.py
python art/posters.py --source . --output rendered
```

The Python stage needs NumPy, SciPy, Rasterio and Pillow. Use `--svg-only` to skip PNG rendering. For the PNG stage, Node.js must be able to load Playwright and its installed Chromium browser. The renderer checks text placement, the masthead and the central square crop of the social image. It refuses remote requests.

The reference build used Python 3.9.6, NumPy 2.0.2, SciPy 1.13.1, Rasterio 1.4.3, Pillow 11.3.0, Node.js 26.13.1 and Playwright 1.66.1. The font stack starts with Helvetica Neue and falls back to Arial and the system sans serif. Different fonts, browser versions and encoders can change PNG bytes.

`data.py` verifies all 12 raster checksums, spatial alignment and bit masks. It independently checks 28 area records, 45 year pairs and eight window tests. `checks.json` records input and output hashes, map scale in SVG units per cell and crop bounds as zero-based column and row offsets. Right and bottom bounds are exclusive. The two print PNGs are 2400 × 3000 pixels. The social preview is 1200 × 630.

## Credit

Taza Research · Contains modified Copernicus Sentinel data (2024, 2026). Landsat imagery courtesy of the U.S. Geological Survey.
