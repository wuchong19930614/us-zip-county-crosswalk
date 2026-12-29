# U.S. ZIP Code to County Crosswalk

Look up counties and county equivalents for **33,791 Census ZIP Code Tabulation Areas (ZCTAs)**. Each match includes a five-digit county FIPS code and the fraction of the ZIP Code area assigned to that county. The data covers the 50 states, DC, and records in AS, GU, MP, PR and VI.

[Download CSV](https://github.com/wuchong19930614/us-zip-county-crosswalk/releases/download/v1.0.1/crosswalk.csv) · [Download JSON](https://github.com/wuchong19930614/us-zip-county-crosswalk/releases/download/v1.0.1/crosswalk.json) · [Try a lookup on QuickWhere](https://quickwhere.com/zip-code-to-county/)

## Cite or verify version 1.0.1

vito (2026). *U.S. ZIP Code to County Crosswalk (2020 Census ZCTAs)* (v1.0.1) [Data set]. Zenodo. [https://doi.org/10.5281/zenodo.25761243](https://doi.org/10.5281/zenodo.25761243)

For a reproducible copy, download both data files above and [SHA256SUMS.txt](https://github.com/wuchong19930614/us-zip-county-crosswalk/releases/download/v1.0.1/SHA256SUMS.txt) into the same directory. Run `shasum -a 256 -c SHA256SUMS.txt` there. The Zenodo archive also includes the source files and examples.

## Example

Which county contains ZIP Code area **01011**? In this dataset it spans two Massachusetts counties. Keep both matches until you have a more precise location.

| County | FIPS | Share of ZCTA land |
| --- | --- | ---: |
| Hampden County, MA | 25013 | 77.5% |
| Hampshire County, MA | 25015 | 22.5% |

Clone the repository and run either example. Both use only standard libraries and work offline.

```sh
git clone https://github.com/wuchong19930614/us-zip-county-crosswalk.git
cd us-zip-county-crosswalk
python3 examples/lookup.py 01011
node examples/lookup.mjs 01011
```

## Use the JSON download in Node.js

Save `crosswalk.json` in your working directory. Keep the leading zero in the five-character lookup key.

```sh
node -e "console.log(require('./crosswalk.json')['01011'])"
```

This prints both Massachusetts matches shown above. The lookup runs locally without installing dependencies.

## Choose a file

| Path | Format | Use |
| --- | --- | --- |
| [data/crosswalk.csv](data/crosswalk.csv) | UTF-8, 46,968 rows plus header | Join datasets using the pair `(zcta, geoid)` |
| [data/crosswalk.json](data/crosswalk.json) | One object keyed by ZCTA | Load the national lookup into memory |
| [zip/010.json](zip/010.json) | One of 896 prefix files | Read just the first three digits of a given code |

Import `zcta` and `geoid` as **text** so leading zeros survive. A join on ZCTA alone can produce multiple rows per input record. The JSON formats use the same fields as the CSV, with the ZCTA as the outer key.

```json
{
  "01011": [
    {"geoid": "25013", "name": "Hampden County", "stateAbbr": "MA", "share": 0.775},
    {"geoid": "25015", "name": "Hampshire County", "stateAbbr": "MA", "share": 0.225}
  ]
}
```

- `zcta` is the five-character 2020 Census area code.
- `geoid` combines the two-digit state or territory code with the three-digit county code.
- `name` and `stateAbbr` identify the county or equivalent and its state or territory.
- `share` is a fraction of the ZCTA's total land area. Where total land is zero, the calculation uses water area, then equal shares if both totals are zero. The snapshot does not flag individual fallbacks.

Rows are sorted by descending published share, then ascending county code. Fractions are rounded to three decimals. Totals can differ slightly from 1, and a zero can represent a tiny intersection or a water-only overlap.

## How often does an area cross a boundary?

| Measure | ZCTAs |
| --- | ---: |
| More than one county record | 10,194 (30.2%) |
| Two or more counties each with at least 5% | 7,690 (22.8%) |
| Records in more than one state or territory | 137 |
| Two or more states or territories each with at least 5% | 90 |

These counts use the published fractions. For the state threshold, sum all county shares within each state **before** applying 5%. For example, [82701](zip/827.json) has two South Dakota records worth 4.4% and 3.5%. Together they meet the threshold at 7.9%.

### Reproduce the state-line analysis

ZCTA 57648 is the closest split in this snapshot. North Dakota accounts for 51.1% and South Dakota for 48.9%. A join that keeps only the largest state drops almost half of this area.

Run the [offline Python example](examples/state_lines.py) from the repository root to generate one row per cross-state area. The script sums county fractions with decimal arithmetic before applying any threshold.

```sh
python3 examples/state_lines.py > cross-state-zctas.csv
```

The CSV contains 134 two-state and three three-state areas. Read the first column as text so that 02861 keeps its leading zero. Shares are fractions of area, not population. Threshold counts go to standard error.

[Explore the 50-state map, all three-state cases and the effect of changing the cutoff](https://quickwhere.com/research/zip-codes-crossing-state-lines/?utm_source=github&utm_medium=referral&utm_campaign=zcta_state_lines&utm_content=crosswalk_readme).

## Geography and sources

This independent QuickWhere snapshot uses the U.S. Census Bureau's [2020 relationship files](https://www.census.gov/geographies/reference-files/time-series/geo/relationship-files.2020.html). The publication date does not change the underlying 2020 ZCTA geography.

1. The [ZCTA-to-county file](https://www2.census.gov/geo/docs/maps-data/data/rel2020/zcta520/tab20_zcta520_county20_natl.txt) supplies area intersections.
2. Connecticut uses nine planning regions in place of the historical eight counties. The [ZCTA-to-county-subdivision file](https://www2.census.gov/geo/docs/maps-data/data/rel2020/zcta520/tab20_zcta520_cousub20_natl.txt) supplies town intersections. Connecticut town codes are mapped to [TIGERweb county subdivisions](https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/Places_CouSub_ConCity_SubMCD/MapServer/1), excluding undefined offshore subdivisions, then summed by planning region.
3. [TIGERweb counties](https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/State_County/MapServer/1) supplies county names and geographic codes. Live layers can change after publication.

[ZCTAs](https://www.census.gov/programs-surveys/geography/guidance/geo-areas/zctas.html) approximate postal areas. Some USPS ZIP Codes have no corresponding ZCTA. Area shares cannot tell you the share of residents or addresses in a county. For a specific property, check the full address against local jurisdiction records.

## Verify or reproduce the downloads

From the repository root, use Python 3.9 or later.

```sh
python3 scripts/export.py --check
python3 scripts/export.py
```

The first command checks identifiers, duplicate records, ordering, share totals, snapshot counts and byte-for-byte agreement with both downloads and [SHA256SUMS](SHA256SUMS). The second regenerates those files from the included prefix files. Neither command fetches new Census data.

## License and corrections

The data, documentation and code in this repository are dedicated to the public domain under [CC0 1.0](LICENSE). QuickWhere is independent of the Census Bureau and USPS. To report a discrepancy, open an issue with the ZCTA, county code and source. Omit personal addresses and coordinates.
