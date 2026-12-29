# Rights, sources and attribution

**Dubai coastline balance · Taza Research · Version 1.0.0 · 29 December 2026**

[Research article and maps](https://taza.ae/research/satellite/dubai-coastline-balance/) · [Source files](https://github.com/taza-ae/dubai-coastline-balance/tree/v1.0.0)

## Credit for republication

> Taza Research (2026). *How 152,125 changes on Dubai’s coast add up to 41 grid cells*. Version 1.0.0. [Study and data](https://taza.ae/research/satellite/dubai-coastline-balance/). [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Source: Taza (https://taza.ae), dubai-coastline. Contains modified Copernicus Sentinel data (2017–2026). Landsat imagery courtesy of the U.S. Geological Survey.

For a figure that uses only the two endpoint maps, use the narrower notice “Contains modified Copernicus Sentinel data (2024, 2026).” Keep the Landsat credit with those figures as well. Identify changes you make, such as cropping, translation or recalculation. Keep the explanation that the measured quantity is a change in mapped class.

## Taza material

© 2026 Taza. The original analysis, explanatory text, transition tables, derived sea masks, figures and publication metadata are available under [Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/). This permits sharing and adaptation, including for commercial use, with attribution, a link to the licence and an indication of changes. Preserve applicable source notices. The [legal code](https://creativecommons.org/licenses/by/4.0/legalcode) governs reuse. Brand marks identify the publisher. No endorsement is implied.

The repository builds on Taza’s *Dubai coastline: the shoreline every year from 1984 and the land each island added*, [version 1.1.2](https://doi.org/10.5281/zenodo.25753247). [Source licence](https://github.com/taza-ae/dubai-coastline/blob/v1.1.2/LICENSE.md) · [Method](https://github.com/taza-ae/dubai-coastline/blob/v1.1.2/METHOD.md). The source DOI identifies the input series at a fixed release. Cite the balance study separately for the comparisons.

* The zone geometries and scene inventory are unchanged copies of `zones.geojson` and `scenes.csv` from the source series, CC BY 4.0.
* Taza extracted 12 binary sea classifications from the annual processing outputs and encoded them as georeferenced one-bit TIFFs. The annual masks used here are included in [src](src/). Refer to [masks.json](src/masks.json) for file and bit-level fingerprints. The upstream archive documents how to make the classifications.
* This study compares classes at matching cells, assigns zones, ranks year pairs, applies neighbourhood screens and prepares the maps and graphics. The analysis uses integer classifications directly. The rounded upstream area table is unnecessary.

## Satellite inputs

**Landsat imagery courtesy of the U.S. Geological Survey.** The Landsat observations used by the source series come from [USGS Landsat Collection 2 Level-2 products](https://www.usgs.gov/landsat-missions/landsat-collection-2-level-2-science-products). The underlying USGS data are [in the public domain](https://www.usgs.gov/faqs/are-landsat-data-cloud-still-considered-be-within-public-domain).

**Contains modified Copernicus Sentinel data (2017–2026).** The [Copernicus Sentinel-2](https://dataspace.copernicus.eu/data-collections/copernicus-sentinel-missions/sentinel-2) inputs were processed into annual water classifications. See the [Copernicus source notice](https://documentation.dataspace.copernicus.eu/FAQ.html) for attribution of modified products.

The original satellite products retain their own terms. No original scene files are distributed here. USGS, ESA and the European Commission have not reviewed or endorsed this study. External software and system fonts retain their respective licences.

## Software

The MIT licence below covers Taza’s Python and JavaScript code, HTML template code, stylesheets and graphics export code, including code embedded in the generated page. The text, figures and data within those files follow the material terms above.

### MIT License

Copyright (c) 2026 Taza (https://taza.ae)

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
