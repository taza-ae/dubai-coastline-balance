# Data dictionary

[Taza Research · Dubai coastline balance](https://taza.ae/research/satellite/dubai-coastline-balance/) · Version 1.0.0

All CSV files use UTF-8, a comma delimiter, one header row and decimal points. Rows are counts unless a field explicitly names a different unit. In a comparison, the earlier year is always first. The sign refers to the **non-sea** count.

## Binary masks and grid geometry

[Source directory](src/) · [Checksums](src/masks.json)

Each `water-YYYY-Rm.tif` is a one-band, one-bit GeoTIFF read as unsigned bytes. **1** marks the annual sea class. **0** marks its complement, including enclosed water. Both are valid codes. The files contain neither reflectance nor per-cell observation counts.

| Nominal cell width | Years included | Columns × rows | Cells per mask | Area per cell |
|---|---|---:|---:|---:|
| 10 m | 2017 through 2026 | 5,514 × 4,953 | 27,310,842 | 100 m² |
| 30 m | 2024 and 2026 | 1,838 × 1,651 | 3,034,538 | 900 m² |

All rasters use WGS 84 / UTM zone 40N (EPSG:32640). The western and eastern edges are at 285,900 and 341,040 m easting. The southern and northern edges are at 2,757,000 and 2,806,530 m northing. The outer rectangle covers 2,731.0842 projected km². Rows start at the north and increase southward. For zero-based column `c`, row `r` and cell side `s` in metres, the centre coordinates are `285900 + (c + 0.5) × s` and `2806530 − (r + 0.5) × s`.

The 30 m grid uses Landsat. The 10 m grid uses Sentinel-2 and substitutes the corresponding Landsat water frequency at cells with fewer than three valid Sentinel-2 observations. The grids align spatially, but the 30 m classification is derived from its own observations. It is not a majority vote over blocks of the 10 m mask.

Each entry of `src/masks.json` is keyed by filename.

| Field | Interpretation |
|---|---|
| `sha256` | SHA-256 of the distributed TIFF bytes. |
| `packed_bits_sha256` | SHA-256 of the decoded band flattened in row-major order and packed by `numpy.packbits`, most significant bit first. Only the end of the complete array is padded with zero bits. |
| `parent_sha256` | Provenance fingerprint of the upstream annual processing file before conversion. These intermediate files are outside this release. Reproduction uses the two other checksums. |
| `minimum_observations` | Lowest count of valid observations across the input grid before substitution. A value of 0 can occur even when all output cells have a class. This minimum does not locate or count fallback cells. |

## Transition counts

At the same row and column the code is twice the earlier bit plus the later bit.

| Code | Earlier | Later | Contribution to balance |
|---:|---|---|---:|
| 0 | Non-sea | Non-sea | 0 |
| 1 | Non-sea | Sea | −1 |
| 2 | Sea | Non-sea | +1 |
| 3 | Sea | Sea | 0 |

| Shared field | Meaning |
|---|---|
| `sea_to_nonsea` | Code 2. Cells leaving sea, or qualifying centres in the window test. |
| `nonsea_to_sea` | Code 1. Cells entering sea, or qualifying centres in the window test. |
| `different` | Sum of the directional counts. Each switched cell contributes once. |
| `difference` | First count minus second. For unscreened comparisons this equals the later non-sea total less the earlier total. |

## Area table

[areas.csv](public/areas.csv) · 28 rows · Unique key `grid_m` and `area`. Years are fixed at 2024 and 2026. Includes all four shared fields.

| Field | Meaning |
|---|---|
| `grid_m` | Width and height of a square cell in projected metres, 10 or 30. |
| `area` | One of the 11 `zone` strings in [zones.geojson](src/zones.geojson), or one of the three summary identifiers below. |
| `total_cells` | All cells in this area, including both unchanged classes. |
| `nonsea_2024` | Number of cells with code 0 or 1. |
| `nonsea_2026` | Number of cells with code 0 or 2. |
| `different_km2` | `different × grid_m² / 1,000,000`. Unsigned area of cells with different endpoint classes. |
| `difference_km2` | `difference × grid_m² / 1,000,000`. Signed change in non-sea classification area. |

The 11 source polygons have longitude and latitude coordinates in WGS 84. Their `properties.zone` identifies the area and `properties.name` supplies its display label. Each geometry is transformed into the raster CRS. Rasterio rasterization with `all_touched=False` uses cell centres. The script rejects overlapping assignments at either resolution.

* `eleven-zones` is the union of all assigned cells.
* `rest-of-grid` contains all cells outside those polygons.
* `full-grid` is the sum of these two disjoint groups.

Do not sum the 14 rows for one grid. This would count some cells three times. Small differences between the nominal area of a zone on each grid arise because different cell centres fall inside it.

## Year pairs

[pairs.csv](public/pairs.csv) · 45 rows · Unique key `start` and `end`. Full 10 m grid only. The four shared fields refer to single cells.

| Field | Meaning |
|---|---|
| `start` | Earlier annual mask, 2017–2025. |
| `end` | Later annual mask, 2018–2026. |
| `absolute_difference` | Absolute value of `difference` in cells. The table is sorted by this value, smallest first. |

Every unordered pair appears once. Intervals range from one to nine years. These are endpoint comparisons, with no division by elapsed time. A cell returning to its original class between the two years is invisible in their comparison.

## Neighbourhood screens

[windows.csv](public/windows.csv) · 8 rows · Unique key `grid_m` and `window_cells`. Full extent, 2024 and 2026. Here the shared fields count window **centres**.

| Field | Meaning |
|---|---|
| `grid_m` | Width of one cell, 10 or 30 m. |
| `window_cells` | Number of cells on each side of a square window, 1, 3, 5 or 7. |
| `window_width_m` | Physical side length in projected metres, `grid_m × window_cells`. |

A centre counts only when the whole square lies inside the raster and every cell in the square has code 1 or every cell has code 2. The 1 × 1 rows reproduce the full-grid directional counts in `areas.csv`. For a 3 × 3 test one entirely uniform 3 × 4 patch surrounded by unchanged cells yields two eligible centres. Windows overlap, so multiplying these counts by the window area would double-count cells. Tests with equal side lengths in metres can also differ because their inputs and aggregation rules differ.

## Scene inventory

[scenes.csv](src/scenes.csv) preserves the complete upstream inventory for 1984–2026, with no 1985 rows. Three of 1,209 entries are marked unreadable. Their years are 2017, 2019 and 2020. This study uses the annual masks specified above. Earlier inventory rows provide provenance for the source series.

| Field | Meaning |
|---|---|
| `year` | Calendar year of the source acquisition. |
| `source` | Collection family, `landsat` or `sentinel2`. |
| `scene_id` | Catalogue identifier of the Landsat scene or Sentinel-2 tile product. |
| `platform` | Satellite name as carried in the source inventory. |
| `date` | Acquisition date in YYYY-MM-DD format. Several tiles or scenes can share one date. |
| `cloud_cover` | Reported scene or tile cloud cover, in percent. This is not a local cloud fraction for the study grid. |
| `note` | Empty for an ordinary record. The three skipped products carry a note explaining their absence. |

| Endpoint year | Input | Inventory rows | Distinct dates | First and last dates |
|---|---|---:|---:|---|
| 2024 | Sentinel-2 | 30 | 19 | 8 January – 8 December |
| 2024 | Landsat | 24 | 18 | 18 March – 13 November |
| 2026 | Sentinel-2 | 30 | 19 | 2 January – 6 December |
| 2026 | Landsat | 24 | 16 | 11 May – 18 October |

A tile may cover only part of the study rectangle. Neither the number of rows nor the number of dates gives the number of valid observations at a particular cell.

## Display files

`atlas.py` builds `packed.json` for the explorer. A span stores an exclusive end column as two unsigned little-endian bytes, followed by one byte holding `4 × zone number + transition code`. The first column of a row is zero and the next span begins at the preceding end. The grid width terminates each row. Zone number 0 denotes the remainder. Numbers 1 to 11 follow the feature order in `zones.geojson`. The Base64 text is embedded in the page. At display scale a screen pixel can represent several cells. Use the TIFFs for analysis.

`public/story.json` describes the study, main graphic, original input citation and table row counts. `lab.json` is the publication record used by Taza Research. Its ordered fields are the slug, archive slot, title, summary, preview filename, caption, credit, upstream source and table inventory. The input DOI refers to the underlying coastline release.
