# ADR 0001: The JST database is downloaded, never committed

**Status:** accepted, 2027-01-01

## Context

The Jordà-Schularick-Taylor Macrohistory Database is licensed CC BY-NC-SA 4.0. Redistributing it
inside an MIT-licensed repository would mix licences, and a copy in the repository would drift from
the authors' releases.

## Decision

`atlas data fetch` downloads `JSTdatasetR6.xlsx` into `data/raw/` (gitignored, or `$ATLAS_DATA`)
and records its URL, time and SHA-256 in `manifest.json`. Only derived figures, tables of
statistics and charts are committed, each with the source credited. Tests use synthetic data in
the same format (`atlas.validation._synthetic`), so CI never needs the file; data checks report
SKIP without it.

## Consequences

Anyone can rebuild every image with two commands. The repository holds no raw observations.
