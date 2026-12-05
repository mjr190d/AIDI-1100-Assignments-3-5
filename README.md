# AIDI-1100 Project — Queens sale above ZIP median?

Given a Queens address and a proposed sale date, predict whether the sale will be above the median of the preceding 12 months of comparable sales in its ZIP.

| Folder | What |
|---|---|
| `harness/` | Agent harness (stages, skills, checks, glossary) used for A3–A5 |
| `projects/assignment-3/` | Research, decisions and feature choices → `A3.md` |
| `projects/assignment-4/` | Training pipeline and experiments → `A4.md` |
| `projects/assignment-5/` | FastAPI serving + ETL → `A5.md` |

## Setup
```bash
uv sync
mkdir -p data/raw && cd data/raw
curl -LO https://home4.nyc.gov/assets/finance/downloads/pdf/rolling_sales/annualized-sales/2024/2024_queens.xlsx
curl -LO https://home4.nyc.gov/assets/finance/downloads/pdf/rolling_sales/annualized-sales/2025/2025_queens.xlsx
curl -LO https://s-media.nyc.gov/agencies/dcp/assets/files/zip/data-tools/bytes/pluto/nyc_pluto_24v2_csv.zip
unzip nyc_pluto_24v2_csv.zip -d pluto_24v2
```
