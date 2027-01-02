# How 152,125 changes on Dubai’s coast add up to 41 grid cells

**Taza Research · 29 December 2026 · Version 1.0.0**

[Explore the two maps](https://taza.ae/research/satellite/dubai-coastline-balance/) · [Get the tables](#download-the-evidence) · [Reproduce the study](#reproduce-the-study) · [Data dictionary](DICTIONARY.md) · [Reuse and credit](NOTICE.md)

Each year we map water connected to the Gulf on a fixed grid around Dubai. The 2024 map had **13,030,748 cells outside the sea mask**. The 2026 map had **13,030,789**. Those totals are 41 cells apart.

Look at the same squares on both maps and a different pattern appears. **76,083** cells went from sea to non-sea. **76,042** went the other way. Add them and 152,125 cells changed class. Subtract them and almost the entire signal cancels.

[![Orange marks cells leaving the sea class and cyan marks cells entering it on the 10 m grid. The balance is 41 more non-sea cells in 2026.](public/main.png)](https://taza.ae/research/satellite/dubai-coastline-balance/)

*2024 and 2026 annual classifications. Thin changes are highlighted for visibility. Use the grids for measurement. Taza Research. Contains modified Copernicus Sentinel data (2024, 2026). Landsat imagery courtesy of the U.S. Geological Survey.*

## Where the counts cancel

Around Palm Jebel Ali, nearly nine cells left the sea class for every one that entered it. In the Creek and canal zone, 10,331 entered and only 88 left. The largest offset appears when we compare all eleven study zones with everything outside them.

| Part of the 10 m grid | Sea to non-sea | Non-sea to sea | All switches | Balance in non-sea cells |
|---|---:|---:|---:|---:|
| Palm Jebel Ali | 24,815 | 2,768 | 27,583 | +22,047 |
| Creek extension and Dubai Water Canal | 88 | 10,331 | 10,419 | −10,243 |
| **All eleven zones** | **63,167** | **29,360** | **92,527** | **+33,807** |
| **Outside the zones** | **12,916** | **46,682** | **59,598** | **−33,766** |
| **Full grid** | **76,083** | **76,042** | **152,125** | **+41** |

The first two rows are examples inside the eleven zones. Only the two bold subtotals should be added to obtain the full grid. The study rectangle includes neighbouring coastal waters and reaches beyond Dubai’s administrative boundary. The zone outlines are measurement frames.

[![Palm Jebel Ali and the Creek at the same scale, with the balance across the eleven zones compared with the rest of the grid.](public/detail.png)](public/detail.svg)

*Both close-ups span 12.5 km on each side. Taza Research. Contains modified Copernicus Sentinel data (2024, 2026). Landsat imagery courtesy of the U.S. Geological Survey.*

## How we picked the years

We compared every pair of ten annual 10 m classifications from 2017 through 2026, then selected the pair with the smallest absolute difference in the two non-sea totals. This is a retrospective illustration. The 45 pairs share years and span different intervals.

* **Closest totals.** The gap was 41 cells for 2024 and 2026. The next smallest was 759 for 2018 and 2021.
* **Second most switches.** Only 2019 and 2024 recorded more, with 152,252. Among the eight pairs two years apart, 2024 and 2026 had both the smallest absolute balance and the most switches.
* **An intervening dip.** The 2025 mask had 12,999,940 non-sea cells, 30,808 fewer than in 2024 and 30,849 fewer than in 2026. A comparison of endpoints misses that variation.

## How much depends on the grid?

Each cell on the finer grid covers 100 projected square metres. The 152,125 switches occupy 15.2125 km² in total. The signed balance is +0.0041 km². These are arithmetic properties of two files. **They cannot establish how much land was reclaimed or lost.**

Two checks show why a physical interpretation would be fragile.

1. **Keep only centres surrounded by the same switch.** On the 10 m grid, requiring all nine cells in a 3 × 3 window to change in the same direction leaves 30,380 centres switching out of sea and 40,924 into sea. The balance reverses to −10,544 centres. The windows overlap. This test describes spatial coherence and does not estimate a corrected area.
2. **Repeat over the same extent on the 30 m Landsat grid.** Here 5,460 cells left sea and 2,657 entered it. At 900 m² per cell the +2,803 balance is +2.5227 km². Pixel size, input instruments and acquisition dates vary together. The two grids share some Landsat information, so this is a sensitivity check rather than independent validation.

We count whole cells before converting to area. For example, the non-sea totals on the 10 m grid are 1,303.0748 and 1,303.0789 km². Subtracting the rounded values 1,303.07 and 1,303.08 would give 0.01 km² and overstate the difference. Extra decimal places preserve the arithmetic and imply no survey accuracy.

## What the masks mean

The source workflow measures the fraction of valid observations classified as water using two spectral indices. It applies a 50% threshold, checks connection to the Gulf and designated open waterways, allows for narrow crossings and filters very small patches. An isolated pond can belong to the non-sea class. Annual masks summarise observations made on different dates. Tides, mixed shoreline pixels, turbidity and the treatment of openings can all move a boundary.

The 10 m workflow uses Sentinel-2 observations. Where a cell has fewer than three valid observations it uses the same year’s Landsat water frequency. The archived minimum was two in both endpoint years. These binary masks do not identify individual fallback cells. See the [source method](https://github.com/taza-ae/dubai-coastline/blob/v1.1.2/METHOD.md) and [sampling notes](DICTIONARY.md#scene-inventory).

## Download the evidence

| File | Rows | Question |
|---|---:|---|
| [areas.csv](public/areas.csv) | 28 | Where did the 2024 and 2026 masks differ on each grid? |
| [pairs.csv](public/pairs.csv) | 45 | How does every pair of years rank on the 10 m grid? |
| [windows.csv](public/windows.csv) | 8 | How many centres remain as the neighbourhood grows? |

[Source GeoTIFFs and checksums](src/) · [Map PNG](public/main.png) / [SVG](public/main.svg) · [Zone comparison PNG](public/detail.png) / [SVG](public/detail.svg) · [Social preview](public/cover.png) · [Graphics notes](art/GRAPHICS.md)

## Reproduce the study

Download the [version 1.0.0 source archive](https://github.com/taza-ae/dubai-coastline-balance/archive/refs/tags/v1.0.0.zip) and unpack it. Run these commands from the directory containing `compare.py`. The tested reference environment used CPython 3.9.6. Keep Python assertions enabled. The scripts overwrite the generated files in the working copy.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python compare.py
python atlas.py
python build.py
```

* `compare.py` verifies the files and decoded masks against [masks.json](src/masks.json), checks grid alignment and zone overlap, and writes the three CSV tables.
* `atlas.py` encodes the two endpoint comparisons and zone memberships into `packed.json`. This is an intermediate file created locally.
* `build.py` uses the tables, packed data, `plot.py`, `story.html`, `balance.css` and `explorer.js` to generate `public/index.html`, `public/story.json` and `lab.json`. Open `public/index.html` locally. The page includes the map data. Keep the images alongside it.

The analysis starts from the 12 included binary masks. Once the dependencies are installed, these steps require no network, keys, satellite downloads or earlier area table. To investigate the separate image classification stage, use the [upstream release](https://doi.org/10.5281/zenodo.25753247) and its scene inventory. Rebuilding imagery from today’s archives can change which scenes are readable.

For independent checks on the tables and a fresh set of SVGs, run the following command.

```sh
python art/posters.py --source . --output rendered --svg-only
```

To regenerate the PNGs as well, install the browser used for the reference export. The tested environment used Node.js 26.13.1 and Playwright 1.66.1.

```sh
npm install --no-save --package-lock=false playwright@1.66.1
npx playwright install chromium
python art/posters.py --source . --output rendered
```

Compare the output with [art/checks.json](art/checks.json). The reference run verified 12 input masks and 81 table rows. The graphic export checks the masthead, text bounds and social crop. Different fonts and browsers can change image bytes. See [art/GRAPHICS.md](art/GRAPHICS.md) for the rendering conventions.

## Citation and reuse

[Taza Research (taza.ae)](https://taza.ae/) (2026). *How 152,125 changes on Dubai’s coast add up to 41 grid cells*. Version 1.0.0. [Study and interactive maps](https://taza.ae/research/satellite/dubai-coastline-balance/).

Original analysis, tables, maps and text are available under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code is available under MIT. See [NOTICE.md](NOTICE.md) for attribution, upstream rights and modifications.

Source: Taza (https://taza.ae), dubai-coastline. Contains modified Copernicus Sentinel data (2017–2026). Landsat imagery courtesy of the U.S. Geological Survey.
