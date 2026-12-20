# Growth, centres and overlapping influence zones

The atlas is an exploratory spatial model for today's EU-27. The observation unit is a **country**, with separate population and economic mean centres. A zone is an area where a country has the highest model score, which can include cells across its borders. No commuting, trade or infrastructure flows were used.

## Reproduce the results

Run from the root with Python 3.10+ and Node.js 18+. The main build and numerical tests use only standard libraries.

```sh
python3 -B analysis/build.py
python3 -B analysis/test_model.py
node analysis/test_map.js
```

Open [the assembled Czech atlas](../results/atlas.html) locally. The HTML has no external runtime dependencies. The source template in `atlas/` is assembled by Python. The Node step computes the exports and the time series for all pairs with the same model as the interactive map.

Two optional checks use [librsvg](https://gnome.pages.gitlab.gnome.org/librsvg/) and a local installation of jsdom, respectively.

```sh
node analysis/preview.js | rsvg-convert -o results/preview.png
node analysis/test_view.js
```

## Input provenance

- The repository's [national annual observations](../data/annual_population_eurostat.csv) provide January 1 totals for 1960–2026. Use DE_TOT throughout Germany's series and EL for GR. For metropolitan France use [INSEE, table 1](https://www.insee.fr/fr/statistiques/8721185) throughout from [population_measurements.csv](../data/population_measurements.csv). Do not splice FR and FX. The 792 earlier measurements are shown separately in the history dialog, with territory and source class. They do not enter the fit.
- [nuts_annual.csv](../data/nuts_annual.csv) contains a subset of Eurostat observations from the companion **eu_teziste** data cache. Population is [demo_r_pjanaggr3](https://doi.org/10.2908/demo_r_pjanaggr3), total sex and age, persons on January 1, 2000–2025. GDP is [nama_10r_3gdp](https://doi.org/10.2908/nama_10r_3gdp), unit MIO_PPS_EU27_2020, millions of purchasing power standards at current prices, 2000–2024. Blank fields are unavailable. The cache has no regional flags. Both national and regional rows are present. Never sum across levels. The original national data and regional downloads come from different snapshots.
- [nuts_points.csv](../data/nuts_points.csv) contains 1,149 NUTS 3 and 234 NUTS 2 points. The companion project computed polygon centroids in a local equirectangular projection from GISCO's 2024 [NUTS 3](https://gisco-services.ec.europa.eu/distribution/v2/nuts/geojson/NUTS_RG_20M_2024_4326_LEVL_3.geojson) and [NUTS 2](https://gisco-services.ec.europa.eu/distribution/v2/nuts/geojson/NUTS_RG_20M_2024_4326_LEVL_2.geojson) polygons at 1:20 million. Coordinates are latitude and longitude in degrees. [boundaries.json](../data/boundaries.json) stores country → polygons → rings → longitude/latitude pairs rounded to four places from the [2021 NUTS 0 map](https://gisco-services.ec.europa.eu/distribution/v2/nuts/geojson/NUTS_RG_10M_2021_4326_LEVL_0.geojson) at 1:10 million. Non-EU shapes are background only. The mask is constant across all years.
- **© EuroGeographics for the administrative boundaries.** See the [GISCO terms for non-commercial use](https://ec.europa.eu/eurostat/web/gisco/geodata/statistical-units) and [Eurostat reuse notice](https://ec.europa.eu/eurostat/help/copyright-notice).

The three extracted files are included for reproducibility. To re-extract from a compatible companion cache, run `python3 -B analysis/import_data.py /path/to/eu_teziste/data/raw`. This reads `nuts_population.csv`, `nuts_gdp_pps.csv`, `nuts/nuts{2,3}_2024.csv` and `nuts/nuts0_2021.geojson`. Review revisions, coverage, flags and geography before replacing the snapshot. The build itself uses only this repository.

## Estimates and limitations

### Growth

For each annual total P, log growth equals 100 ln(P[t]/P[t−1]). The trailing trend is 100 times the OLS slope of ln(P) against year for eleven observations spanning ten years. Each one-year estimate uses the previous observation times exp(previous slope). The first forecast is for 1971. The model uses past years only, with the current vintage of historical data. This retrospective test cannot reconstruct which releases were available at a historical date.

[backtest.csv](../results/backtest.csv) gives mean absolute percentage error by country for 1971–2026. Each of the 1,512 observations receives equal weight. The trend averages **0.42%** and the last-value baseline **0.65%**. The baseline performs better in Germany and Portugal. Breaks such as Cyprus in 1975 are retained, so large jumps can reflect changes in statistical coverage. These are one-year estimates inside the sample period.

### Weights and positions

[centres.csv](../results/centres.csv) has one row per country and year. It retains the population source, flags, log rate, trend, forecast, map weights, coordinates, position years and relative shares. The starting populations for Spain and Portugal include islands. For the map, multiply those totals by the fraction outside ES63, ES64, ES70, PT20 and PT30 in the corresponding regional population file. The fraction uses 2000 before that year and 2025 in 2026. Exclude FRY throughout. For each metric separately, divide the mapped mass by the year's EU-27 sum. GDP shares are relative economic weights, unsuitable for reading real GDP growth.

Convert each region's geographic centroid to a unit vector, sum vectors weighted by regional population or GDP, then recover latitude and longitude from the direction of the sum. This assumes all mass is at the region's centroid. Luxembourg and Cyprus each have a single NUTS 3 point. Apparent precision of stored coordinates exceeds the resolution of the underlying estimates.

- Population uses complete sets of 2024 NUTS 3 codes only. For missing years take the closest complete position, preferring the earlier year on a tie. The `pop_nuts_sum` refers to that position year. All 27 have contemporaneous positions in 2014–2025. Earlier years with borrowed positions are scenarios for changing national weights, particularly before 2000. All positions in 2026 come from 2025.
- The absolute difference between the regional sum and the corresponding map population exceeds 1% in Romania during 2005–2011 and Portugal during 2022–2025. These may reflect different population concepts or revisions. The regional data determine relative location only. The atlas flags these discrepancies.
- GDP uses complete NUTS 3 partitions where possible, then NUTS 2. Sum included regions only, excluding extra-regio output. Belgium in 2000–2002 uses national GDP and the 2003 location. Resolution changes can create apparent movement, especially in 2024. The displayed shift is the great-circle distance from the earliest complete centre for that metric, suppressed for borrowed positions.

### Spatial competition

Use a spherical Lambert azimuthal equal-area grid centred at 52° N, 14° E. Each of the 41,121 land cell centres represents 100 km². Distances are great-circle kilometres on a sphere with radius 6371.0088 km. Coastlines and small islands are approximate. The grid steps, 40 km softening distance and two-thirds threshold are modelling choices, without calibration to observed interactions.

For centre i with weight wᵢ, score a cell x as wᵢ / (dᵢₓ² + 40²). Assign it to the leading centre, even across a border. Mark all centres reaching at least two thirds of the maximum. If at least two qualify, the cell counts once for each participant and once for each unordered participating pair. Triple and higher intersections are a subset of pairwise overlap. Changing the threshold or distance decay changes results.

- [zones.csv](../results/zones.csv) contains dominant and shared km² by year, metric and country. Dominant areas partition the grid. Shared areas can extend outside a centre's dominant zone. A small centre can have zero dominant cells.
- [connections.csv](../results/connections.csv) contains all 351 unordered pairs per year and metric, including pairs with no shared cells. Distance measures proximity. Gravity is wᵢwⱼ / (dᵢⱼ² + 40²), scaled so the largest pair in each year and metric equals 100. Its time series measures relative strength. Overlap and multiway areas are in km². Do not add them together.
- The network displays up to five leading links from the selected centre and contextual links from the top 22 overall. The second-country selector lets you inspect any pair's history, independently of map filtering. Curves are schematic. Only EU centres compete and there are no barriers or travel-time corrections.

## Annual animations

After building the model, run `node analysis/timelapse.js` with `rsvg-convert` (librsvg), FFmpeg and the Noto Sans font installed. The country GIF is 1400 × 1000 and the regional GIF is 1600 × 1000. Both loop. Pass `--regions` to build only the regional animation, snapshot and rankings. Each frame uses a single year of data with no interpolation. To render just the final frames into the system temporary directory, add `--preview`.

- [Country animation](../results/population-1960-2026.gif) uses `map_population` at each country's estimated population centre. Each year lasts 0.4 seconds, with a three-second hold on the last frame. The counter reports positions borrowed from another year. The dashed circle compares sizes only and follows the current centre. National changes refer to the same geographical exclusions as the atlas, including the estimated shares for Spain and Portugal.
- [Regional animation](../results/regions-2014-2025.gif) uses complete January 1 population records for the 1,149 retained NUTS 3 regions. Each year lasts three seconds with a six-second hold on the final [2025 frame](../results/regions-2025.png). Points are fixed at regional centroids. Numbered badges connect to the points by leader lines. [Regional labels](https://docs.ted.europa.eu/eforms/latest/reference/code-lists/nuts.html) are shortened or translated for display. In particular BG412 refers to Sofia province, distinct from the capital BG411. Regional and national totals can differ due to revisions and population definitions described above.
- [Regional rankings](../results/region-rankings.csv) are recalculated each year from 2015 through 2025 across all 1,149 regions. For year t, rank by 100 × (P[t] / P[2014] − 1). The ten largest positive changes are shown in teal, the ten most negative in orange. Rank before rounding to one decimal on screen, breaking exact ties by ascending NUTS code. The baseline frame has no ranks. The accompanying CSV retains six decimal places and both population counts.
- For both, the total and sidebar percentages are cumulative relative to the first frame. Only the country sidebar keeps a fixed selection. Each small line uses its own vertical range over the full period. Compare the numeric percentages to judge the size of changes across places. Colour is neutral for changes smaller than 0.05% in magnitude. Increasing intensity begins at 15% and 30% nationally, 6% and 12% regionally. Source breaks can contribute to abrupt changes.

## Population vs economic centres and capital concentration

`python3 -B analysis/divergence.py` writes two tables from the NUTS 3 snapshot. A country-year is kept only when every retained NUTS 3 region of that country has both population and GDP, and only up to 2023, because NUTS 3 GDP for 2024 covers 427 of 1,149 regions. Outermost regions are excluded as above. Malta is kept in the gap table, while Luxembourg and Cyprus (one region each) are not computed.

- [centre-gap.csv](../results/centre-gap.csv) holds the population- and GDP-weighted mean centres from the same regions and year, the great-circle distance between them (`gap_km`), and each centre's distance to the core NUTS 3 region of the capital. Unlike `centres.csv`, no positions are borrowed from other years, so the series start in different years (Germany, Latvia, Poland, the Netherlands, Portugal and Finland in 2014).
- [capital-share.csv](../results/capital-share.csv) holds the capital area's share of national population and GDP and the ratio of GDP per inhabitant in the capital area to the rest of the country. Capital areas are listed in [capital_areas.csv](../data/capital_areas.csv): the capital city plus the adjoining NUTS 3 regions of its commuter belt, approximating Eurostat metropolitan regions. Malta, Luxembourg and Cyprus are left out. The choice of belt moves the levels, especially the per-head ratio. Regional GDP is counted at the place of work, so commuting raises the capital's GDP per inhabitant. Irish GDP is distorted by multinational accounting.

`python3 -B analysis/linkedin_charts.py` turns both tables into six English 1080 × 1350 SVG slides in [results/linkedin](../results/linkedin/). `analysis/render_linkedin.py` converts them to PNG and one `carousel.pdf`, using `rsvg-convert` when it is installed and otherwise CairoSVG with pypdf:

```sh
python3 -B analysis/divergence.py
python3 -B analysis/linkedin_charts.py
uv run --with cairosvg --with pypdf python -B analysis/render_linkedin.py
```

The slides use Noto Sans. CairoSVG reads only the first font family, so set `LINKEDIN_FONT` (for example `LINKEDIN_FONT=Roboto`) when Noto Sans is not installed. The bundled PNG and PDF files were rendered with Roboto.

## Natural change, migration and ageing

`analysis/import_demography.py` extracts births, deaths, population on January 1, median age, the share aged 65+ and the old-age dependency ratio for the 1,149 NUTS 3 regions, 2014–2025, from Eurostat [demo_r_gind3](https://doi.org/10.2908/demo_r_gind3) and [demo_r_pjanind3](https://doi.org/10.2908/demo_r_pjanind3) into [nuts3_demography.csv](../data/nuts3_demography.csv). The bundled extract was downloaded on 20 December 2026. Pass `--download <new empty folder>` to fetch fresh SDMX-CSV files, or a folder that already holds them. The `note` column records Eurostat flags and the two repairs:

- Croatia recoded its continental counties in NUTS 2021, and births and deaths before 2020 exist only under the NUTS 2016 codes. The counties are unchanged and births match one to one, so HR041–HR04E are mapped to HR021–HR065. Populations always come from the current codes.
- Five Sardinian provinces (ITG2D–ITG2H) lack 2019 deaths. The 2018 value is carried forward.

`python3 -B analysis/demography.py` splits each region's change from January 1, 2014 to January 1, 2025 into natural change (births minus deaths, 2014–2024) and net migration (the remainder). This matches Eurostat's "net migration plus statistical adjustment", so census revisions and register corrections end up in migration. This matters for Croatia and Poland after the 2021 census round. People displaced from Ukraine are counted differently between countries.

- [growth-components.csv](../results/growth-components.csv) gives one row per region: both components, rates relative to the 2014 population, a four-way type (growing with natural increase, growing only through migration, shrinking despite net inflow, shrinking with net outflow), median age in 2014 and 2025, and the share aged 65+ in 2025.
- [growth-components-countries.csv](../results/growth-components-countries.csv) gives one row per country plus EU-27: the components, the population share and number of regions of each type, and the same figures for the capital area against the rest of the country, using [capital_areas.csv](../data/capital_areas.csv). Capital-area median ages are population-weighted means of regional medians, an approximation.

`python3 -B analysis/linkedin_demography.py` draws the seven slides in [results/linkedin-demography](../results/linkedin-demography/). `analysis/render_linkedin.py` renders both carousels, or only the folders given as arguments.

## Regional convergence

`python3 -B analysis/convergence.py` measures whether poorer regions catch up in GDP per inhabitant (PPS, current prices). It uses balanced panels only: every region of every included country must have population and GDP in every year of the window. The last year is 2023.

| Sample | Level | Years | Countries | Regions | Role |
| --- | --- | --- | --- | --- | --- |
| `main` | NUTS 2 | 2014–2023 | 27 | 234 | Main estimate |
| `main_excl_ie` | NUTS 2 | 2014–2023 | 26 | 231 | Without Ireland, whose GDP reflects multinational accounting |
| `nuts3` | NUTS 3 | 2014–2023 | 26 (no IE) | 1,141 | Finer regions, more commuting distortion |
| `long` | NUTS 2 | 2003–2023 | 19 | 135 | Longer window. Lacks DE, DK, EL, HR, IE, NL, PL and PT, whose 2024 NUTS 2 boundaries have no complete back series |

- **Beta convergence** ([convergence-estimates.csv](../results/convergence-estimates.csv)). OLS of each region's average annual log growth of GDP per head on the log of its starting level, both relative to the sample's EU average. The slope is the same as with unscaled values, because the EU average shifts every region by the same amount. Standard errors are heteroskedasticity-robust (HC1). Implied speed λ = −ln(1 + βT)/T and half-life ln 2/λ. The *within countries* specification adds country fixed effects (within transformation), so each region is compared only with other regions of its own country. Single-region countries drop out of that specification. Regions are unweighted.
- **Theil decomposition** ([inequality.csv](../results/inequality.csv)). Population-weighted Theil T index of regional GDP per head for each year, split exactly into a between-country term (national totals) and a within-country term (each country's regional Theil, weighted by its GDP share). The file also gives the standard deviation of log GDP per head (unweighted sigma convergence) and the population-weighted coefficient of variation.
- **Per country** ([inequality-countries.csv](../results/inequality-countries.csv)). Population-weighted coefficient of variation, Theil index and richest-to-poorest ratio across NUTS 3 regions, for every year in which a country with three or more regions is complete.
- [convergence-regions.csv](../results/convergence-regions.csv) holds the regional inputs: GDP per head, indices relative to the EU and to the country, and annual growth relative to both.

Caveats: GDP is counted at the place of work, so commuter belts look poorer and core cities richer, more at NUTS 3 than at NUTS 2. PPS at current prices adjusts for national price levels but not for inflation over time, so only relative measures are used. Nine years is a short window for beta convergence, and outliers such as Southern Ireland (IE05) or Western Macedonia (EL53, lignite phase-out) move single-period estimates.

`python3 -B analysis/linkedin_convergence.py` draws the six slides in [results/linkedin-convergence](../results/linkedin-convergence/), which `analysis/render_linkedin.py` renders together with the other carousels.
