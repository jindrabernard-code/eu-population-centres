# Population centres of EU member states

Where is the population centre (mean centre of population) of each of the 27 current EU member states, how has it moved since the first reliable population census, and how did the states and their main urban centres grow along the way?

This repository is the data companion of a paper in preparation. It currently holds only the reference data on census history. Code, harmonised census series and results will follow.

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

Work in progress. Only the census reference table is published so far.
