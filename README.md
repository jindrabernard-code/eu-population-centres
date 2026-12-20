# Population centres of EU member states

Where is the population centre (mean centre of population) of each of the 27 current EU member states, how has it moved since the first reliable population census, and how did the states and their main urban centres grow along the way?

This repository is the data companion of a paper in preparation. It combines reference data on census history and national populations with an exploratory model of population growth, economic centres and spatial interaction.

## Annual population animations

[**27 countries, 1960–2026**](results/population-1960-2026.gif) · [**1,149 regions, 2014–2025**](results/regions-2014-2025.gif)

Each frame represents January 1 of one year. Circle area tracks population on a fixed scale within each GIF. Teal indicates growth since the first frame and orange indicates decline. The dashed circles in the national animation preserve the 1960 size at each current location. The regional animation ranks the ten largest percentage increases and decreases since 2014 each year. Numbers on the map link to the two lists. [2025 snapshot](results/regions-2025.png) · [Annual rankings with NUTS codes](results/region-rankings.csv). [Data coverage and rendering instructions](analysis/README.md#annual-animations).

## Capitals pulling away (English carousel)

[**Six slides, PDF**](results/linkedin/carousel.pdf) · [PNG files](results/linkedin/). Since 2000 the capital areas of the fastest-converging states have taken a larger share of national GDP: Sofia rose from 29% to 46% of Bulgaria's GDP, Vilnius from 34% to 46%, Budapest from 43% to 50% and Bucharest from 22% to 29%. In Bulgaria the GDP centre moved from 12 to 34 km away from the population centre. [Gap between centres](results/centre-gap.csv) · [Capital-area shares](results/capital-share.csv) · [Method and caveats](analysis/README.md#population-vs-economic-centres-and-capital-concentration).

## Births, migration and ageing (English carousel)

[**Seven slides, PDF**](results/linkedin-demography/carousel.pdf) · [PNG files](results/linkedin-demography/). Between 2014 and 2025, 960 of 1,149 regions recorded more deaths than births. The EU-27 grew by 2.0%: natural change was −1.8% and net migration +3.8%. 36% of Europeans live in regions that grow only through migration. Regions that lost more than 10% of their population added 4.3 years to their median age, against about 1 year in growing regions. [Regional components](results/growth-components.csv) · [Country summary](results/growth-components-countries.csv) · [Method and caveats](analysis/README.md#natural-change-migration-and-ageing).

## Convergence across and within countries (English carousel)

[**Six slides, PDF**](results/linkedin-convergence/carousel.pdf) · [PNG files](results/linkedin-convergence/). Across 234 NUTS 2 regions, 2014–2023, poorer regions grew faster than the EU average: β = −0.018 a year, so half of a region's gap closes in about 34 years. Measured against their own country's regions, the half-life is about 135 years, and over 2003–2023 within-country convergence is zero. In the 19-state panel since 2003, the between-country part of regional inequality (Theil) fell by 82% and the within-country part rose by 17%. [Estimates](results/convergence-estimates.csv) · [Inequality decomposition](results/inequality.csv) · [Method and caveats](analysis/README.md#regional-convergence).

## Explore the atlas

[Download the interactive atlas](results/atlas.html) and open the saved HTML in a browser. The interface is in Czech and works offline. Select a country, play the timeline, switch between population (1960–2026) and GDP in purchasing power standards (2000–2024), or compare any two centres. Historical observations before 1960 are available separately.

![EU population and GDP centres in 2024 with the strongest links from Czechia highlighted](results/preview.png)

**© EuroGeographics for the administrative boundaries.** Eurostat, GISCO and INSEE. The zones and links are model estimates. Only 2014–2025 has complete same-year NUTS 3 population coverage for all 27 states. Hollow markers use a position from a different year. [Methods, data provenance, caveats, tests and build instructions](analysis/README.md).

| Results | Coverage |
| --- | --- |
| [Annual centres, growth and weights](results/centres.csv) | 1,809 country-years |
| [Modelled influence zones](results/zones.csv) | 2,484 country-year-metric rows |
| [Pairwise distances, gravity and intersections](results/connections.csv) | 32,292 pair-year-metric rows |
| [One-year growth backtest](results/backtest.csv) | 56 forecasts per state |

## Research scope

- **States:** the 27 current EU member states, always within their present-day borders.
- **Period:** from the first complete census with published counts for small territorial units (municipalities, parishes, districts) up to the 2021 census round, extended with Eurostat annual estimates.
- **Main measure:** the population-weighted mean centre, computed on the sphere. The median centre is a robustness check.
- **Growth:** average annual log growth of each state's population and of its largest functional urban areas, plus primacy (share of the largest agglomeration).

Overseas and outermost regions (French DOM, Azores, Madeira, Canary Islands, Ceuta and Melilla) are excluded from the main specification.

## Data

### `data/first_censuses.csv`

The first complete census for each state and the first census taken by the state as an independent country.

| Column | Meaning |
| --- | --- |
| `country`, `iso2` | Member state and its ISO 3166-1 alpha-2 code |
| `first_full_census_year` | Year of the first complete census on today's territory (or a part of it) |
| `first_full_census_note` | What that census was, and which later census counts as the first modern one |
| `first_census_of_independent_state` | First census held by the state itself |
| `border_notes` | Border changes that matter when rebuilding series in today's borders |
| `verified` | `yes` if every year in the row was confirmed against the listed sources, `partly` otherwise (the unconfirmed part is named) |
| `sources` | Pages the row was checked against, separated by spaces |

The table was checked in December 2026 against web pages of national statistical offices and academic literature. It is a working reference, not a citation source: cite the primary census publications instead.

The Habsburg Monarchy held its first general census on 31 October 1857. Austria, Czechia, Slovakia, Hungary, Slovenia, Croatia and Transylvania (Romania) therefore share a common starting point, although 1869 is usually treated as the first modern census in the region.

### `data/population_measurements.csv`

Total population of each member state at each census, register count or official estimate that could be found, from the first measurement to the most recent one. 1,354 values in total.

| Column | Meaning |
| --- | --- |
| `country`, `iso2` | Member state |
| `year`, `reference_date` | Year of the measurement and, where the source gives it, the exact reference date |
| `population` | Total population, persons |
| `measurement_type` | `census`, register count, official estimate, or what the source states |
| `territory` | Territory the figure refers to (present-day borders or borders of the time) |
| `source_type` | `official_nso`, `academic` or `secondary_unverified` (see below) |
| `source_name`, `source_url` | Exact table or publication the value was taken from |
| `comment` | Population concept, rounding, territorial caveats and warnings |

**Source types**

- `official_nso`: taken directly from a table or publication of the national statistical office, downloaded through its API or file.
- `academic`: taken from a scholarly publication.
- `secondary_unverified`: taken from English Wikipedia or Wikidata because no official table was retrieved. Every such row carries the comment "UNVERIFIED secondary source" together with the source that Wikipedia or Wikidata itself cites. Do not cite these values. Replace them with the primary census publication first.

**Coverage**

| Country | Official values (years, count) | Unverified values (years, count) | Official source |
| --- | --- | --- | --- |
| Austria | 1869–2021 (14) | – | Statistik Austria |
| Belgium | – | 1846–2021 (18) | – |
| Bulgaria | – | 1880–2021 (18) | – |
| Croatia | – | 1857–2021 (17) | – |
| Cyprus | – | 1881–2021 (15) | – |
| Czechia | 1754–2021 (21) | – | CZSO |
| Denmark | 1769–2011 (32) | – | Statistics Denmark |
| Estonia | 1919–2026 (99) | – | Statistics Estonia |
| Finland | 1750–2025 (276) | – | Statistics Finland |
| France | 1946–2026 (81) | 1806–1931 (12) | INSEE |
| Germany | – | 1870–1950 (7) | – |
| Greece | – | 1828–2021 (16) | – |
| Hungary | 1900–2026 (36) | 1870–1890 (3) | KSH; Magyarország a XX. században (academic) |
| Ireland | 1841–2022 (26) | – | CSO |
| Italy | 1861–2001 (14) | – | Istat |
| Latvia | 1920–2026 (85) | – | Official Statistics Portal of Latvia |
| Lithuania | – | 1923–2021 (3) | – |
| Luxembourg | – | 1821–2021 (19) | – |
| Malta | – | 1842–2021 (18) | – |
| Netherlands | 1900–2026 (127) | – | CBS |
| Poland | – | 1921–2021 (42) | – |
| Portugal | 1864–2021 (16) | – | INE Portugal |
| Romania | – | 1859–2021 (13) | – |
| Slovakia | – | 1869–2021 (16) | – |
| Slovenia | – | 1857–2021 (17) | – |
| Spain | – | 1857–2021 (16) | – |
| Sweden | 1749–2025 (277) | – | Statistics Sweden |

**Caveats**

- Territory differs between sources. Czechia, Austria, Hungary, Italy and Ireland are given in present-day borders. Most other series use the borders of the time. Check the `territory` column before comparing years.
- The population concept changes over time (present, de jure, usual resident). The `comment` column notes it where the source states it.
- Sweden, Finland, Estonia, Latvia (after 1946), the Netherlands, Hungary and France (after 1946) are annual series, not census-only series.
- Known gaps: Dutch censuses 1795–1889, Lithuanian censuses 1959–1989, German figures in present-day borders before 1950, and Italian censuses 2011 and 2021. Eurostat annual values cover all states from 1960.
- German values before 1950 refer to the borders of the German Reich and are not comparable with present-day Germany.

### `data/annual_population_eurostat.csv`

Population on 1 January for all 27 states, 1960–2026, from Eurostat dataset [demo_gind](https://ec.europa.eu/eurostat/databrowser/view/demo_gind/default/table) (retrieved 10 December 2026). Germany appears twice: `DE` follows the territory of the former Federal Republic before 1991, `DE_TOT` includes the former GDR. France appears as `FR` (from 1982, including overseas departments) and `FX` (metropolitan France).

## Further data sources

| Source | Content | Use |
| --- | --- | --- |
| Eurostat GEOSTAT 1 km² grid | Population grid 2006, 2011, 2018, 2021 | Present-day reference points |
| Eurostat GISCO (NUTS, LAU) | Regional and municipal boundaries | Present-day borders |
| JRC GHS-POP | Population raster 1975 to 2030 | Consistent series 1975 to 2020 |
| HYDE 3.x | Reconstructed historical population grid | Fallback only where no census units exist |
| National historical censuses and municipal lexicons | Municipal and district counts | Core of the paper |
| MPIDR Population History GIS, CShapes 2.0 | Historical boundaries | Boundary harmonisation |

## Related work

- [eu-teziste-matlab](https://github.com/jindrabernard-code/eu-teziste-matlab): the geographic centroid of the EU as a whole, 2000 to 2025.

## Status

The regional model estimates national mean centres from NUTS points. Municipal harmonisation, historical centre reconstruction from censuses, median centres, functional urban areas and primacy remain open research tasks.
