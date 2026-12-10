# Population centres of EU member states

Where is the population centre (mean centre of population) of each of the 27 current EU member states, how has it moved since the first reliable population census, and how did the states and their main urban centres grow along the way?

This repository is the data companion of a paper in preparation. It currently holds reference data on census history and national population totals. Code, harmonised census series and results will follow.

## Scope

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

## Planned data sources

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

Work in progress. Published so far: the census reference table, national population measurements and Eurostat annual population.
