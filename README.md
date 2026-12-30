# Ethiopian Treasury Bill & Policy Analysis

A Python command-line tool that automates the collection, parsing, and analysis of Treasury Bill data from the **National Bank of Ethiopia (NBE)**. The tool also collects Ethiopian inflation and FX (foreign exchange) rate data, writes everything into CSV files, and generates publication-ready charts for research and analysis.

This is an Ethiopia-focused successor to the two-country (Kenya + Ethiopia) `eastbills` project: all stages of the pipeline — scraping, parsing, analysis, and visualization — operate on Ethiopian data only, across all four NBE tenors (28, 91, 182 and 364 days).

---

## Features

- Scrapes the NBE treasury bills page and the Hugging Face FX rate dataset (Ethiopia)
- Downloads targeted Ethiopian inflation report PDFs from the Ethiopian Statistical Service (ESS)
- Parses Ethiopian T-Bill data from HTML and inflation data from PDF sources
- Scrapes and parses monthly FX rates for Ethiopia
- Writes cleaned datasets into CSV files
- Calculates weighted-average monthly yields per tenor (28/91/182/364 days), term-structure yield spreads against the 28-day bill, local real yields (inflation-adjusted), and FX-adjusted real yields
- Generates publication-ready vector PDF charts (nominal yields, yield spreads, real yields, inflation, FX rates)
- Produces a summary statistics table for the Ethiopian T-Bill dataset
- CLI built with `argparse` for easy command-line control

---

## Data Pipeline Overview

The tool is organized into a multi-stage pipeline. Each stage can be run independently or chained together:

```
Scraping → Parsing → Analysis → Graphs/Summary
```

### Stage 1: Scraping

| Source | Data | Scraper |
|--------|------|---------|
| NBE treasury bills page | Ethiopian T-Bill HTML | `scrapers/web_scraper.py` → `WebScraper.eth_scrape()` |
| Hugging Face dataset | Ethiopia FX rate HTML | `scrapers/web_scraper.py` → `WebScraper.eth_fx_scrape()` |
| ESS inflation reports | Ethiopian inflation PDFs | `scrapers/inflation_rates.py` → `get.ethiopia()` |

The inflation scraper downloads a curated, hardcoded list of ESS CPI report PDFs (each report's table layout differs enough that automatic link discovery is unreliable) into `data/inflation_rate_pdfs/` as `0.pdf`–`3.pdf`.

### Stage 2: Parsing

| Data | Parser |
|------|--------|
| Ethiopian T-Bill HTML → CSV | `parsers/eth_methods.py` → `EthiopianParserMethods` |
| Ethiopian inflation PDFs → CSV | `parsers/modules.py` → `Parser.inflation.ethiopia()` |
| Ethiopia FX rate HTML → CSV | `parsers/modules.py` → `Parser.fx_rates.ethiopia()` |

Notes on the parsers:

- The T-Bill parser extracts auction result tables from the NBE page's accordion sections, deduplicates them by auction number, normalizes the NBE's varying column phrasings into a canonical schema, coerces numeric fields, and derives each auction's issue number and date.
- The inflation parser reads the monthly CPI table from each PDF (EFY-labeled), anchors the series on the report's latest month, converts Ethiopian Fiscal Year (EFY) labels to Gregorian dates, and deduplicates overlapping reports.
- The FX parser aggregates the multi-frequency rate table into one rate per month (averaging intra-month observations) and normalizes all dates to the 1st of the month.

### Stage 3: Analysis & Visualization

| Analysis | Description |
|----------|-------------|
| Monthly weighted-average yields | Yield per tenor (28/91/182/364 days), weighted by amount accepted |
| Yield spreads | Term-structure spread of each tenor's monthly yield over the 28-day monthly yield |
| Local real yields | Nominal yield minus annualized inflation (3-month moving average) |
| FX-adjusted real yields | Local real yield minus annualized FX depreciation (3-month moving average) |
| Summary statistics | Descriptive statistics (count, mean, std, min, max, quartiles) across the Ethiopian T-Bill dataset |

All charts are saved as vector PDFs to `data/results/`.

---

## Project Structure

```
et_policy/
├── main.py                      # Main CLI entry point
├── paths.py                     # All file paths and directory definitions
├── requirements.txt             # Python dependencies
├── scrapers/
│   ├── __init__.py
│   ├── web_scraper.py           # Scrapes HTML pages (NBE T-Bills, Ethiopia FX rates)
│   └── inflation_rates.py       # Downloads Ethiopian inflation report PDFs
├── parsers/
│   ├── __init__.py
│   ├── modules.py               # Parser orchestration (tbills, inflation, fx_rates, Write_tocsv)
│   └── eth_methods.py           # Ethiopian T-Bill HTML parsing logic
├── manipulation/
│   ├── __init__.py
│   ├── analysis.py              # Financial calculations & summary statistics
│   └── graphs.py                # Matplotlib chart generation
└── data/                         # All output data (created at runtime)
    ├── inflation_rate_pdfs/      # Downloaded Ethiopian inflation report PDFs
    ├── results/                  # Generated charts (PDF) and summary CSV
    ├── NBE.gov.html              # Scraped Ethiopian T-Bill page
    ├── ethiopia_fx_rates.html    # Scraped Ethiopia FX rate HTML
    ├── ethiopian-tbills.csv       # Parsed Ethiopian T-Bill data
    ├── ethiopian_inflation_rates.csv
    └── ethiopia_fx_rates.csv
```

---

## Installation and Setup

1. Clone the repository and enter it.

2. Create and activate a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate    # On Windows use: .venv\Scripts\activate
```

3. Install dependencies:

```bash
pip install -r requirements.txt
```

---

## Usage

Run the project script with Python. To view all available options:

```bash
python main.py --help
```

### CLI Flags

| Flag | Short | Description |
|------|-------|-------------|
| `--run` | `-r` | Scrape the NBE T-Bill page and the Ethiopia FX rate HTML from Hugging Face |
| `--ethiopia` | | Parse Ethiopian T-Bills from the scraped HTML into a CSV |
| `--inflation` | | Download the Ethiopian inflation report PDFs and parse them into a CSV |
| `--fx` | | Parse the Ethiopia FX rate HTML file into a CSV |
| `--graphs` | | Generate all yield, real yield, inflation and FX charts |
| `--summary` | `-s` | Generate the Ethiopian T-Bill summary statistics table |

### Important Notes

**Execution order matters.** The flags are processed in the order listed above. For a full pipeline run from scratch:

```bash
python main.py --run --ethiopia --inflation --fx --graphs --summary
```

**Overwrite prompts.** The web scraper prompts interactively before overwriting an existing scraped HTML file. The inflation PDF scraper skips files that already exist, so cached reports are reused rather than re-downloaded.

### Example Commands

Scrape the source pages:

```bash
python main.py --run
```

Parse Ethiopian T-Bills from already-scraped HTML:

```bash
python main.py --ethiopia
```

Download and parse inflation data:

```bash
python main.py --inflation
```

Parse FX rate HTML into a CSV:

```bash
python main.py --fx
```

Generate all charts (requires parsed CSVs to exist):

```bash
python main.py --graphs
```

Generate summary statistics:

```bash
python main.py --summary
```

---

## Output Files

### T-Bill Data

| File | Description |
|------|-------------|
| `data/ethiopian-tbills.csv` | Parsed Ethiopian T-Bill auctions, all tenors |

### Inflation Data

| File | Description |
|------|-------------|
| `data/ethiopian_inflation_rates.csv` | Ethiopian monthly inflation |

### FX Rate Data

| File | Description |
|------|-------------|
| `data/ethiopia_fx_rates.csv` | Monthly Ethiopia FX rates |

### Charts (saved to `data/results/`)

| File | Description |
|------|-------------|
| `time-series-yield-curve.pdf` | Nominal yield curves for all four tenors (28/91/182/364 days) |
| `yield_spread_et.pdf` | Term-structure yield spreads of the 91-, 182- and 364-day tenors over the 28-day tenor |
| `local_real_yield_tenor_comparison.pdf` | Inflation-adjusted real yields, 4-panel by tenor |
| `real_yield_fx_tenor_comparison.pdf` | FX-adjusted real yields, 4-panel by tenor |
| `annualized_inflation_et.pdf` | Annualized inflation with 3-month moving average |
| `annualized_fx_rate_et.pdf` | Annualized FX depreciation with 3-month moving average |
| `summary.csv` | Descriptive statistics summary table |

---

## Canonical T-Bill Schema

All parsed T-Bill data follows this column structure:

| Column | Description |
|--------|-------------|
| `Tenor` | Bill maturity (28 DAYS, 91 DAYS, 182 DAYS, 364 DAYS) |
| `Maturity Date` | Date the bill matures |
| `Amount Offered (Millions)` | Total amount offered at auction |
| `Bids Received (Millions)` | Total competitive + non-competitive bids |
| `Total Amount Accepted (Millions)` | Amount actually accepted by the central bank |
| `Weighted Average Yield (Annual in %)` | Yield weighted by accepted amount |
| `Weighted Average Price (Per 100)` | Price weighted by accepted amount |
| `Issue Number` | Auction issue identifier |
| `Issue Date` | Date the bill was issued |
| `Country` | Ethiopia |
| `Currency` | ETB |

---

## Methodology Notes

- **Monthly yields** are amount-weighted: `Σ(yield × accepted) / Σ(accepted)` per calendar month, per tenor.
- **Annualized inflation** compounds the monthly rate twelve times: `(1 + monthly)¹² − 1`, then takes a 3-month moving average.
- **Annualized FX depreciation** compounds the month-over-month rate change: `(rateₜ / rateₜ₋₁)¹² − 1`, then takes a 3-month moving average. The August 2024 structural devaluation of the birr produces an extreme spike under this compounding method, which is visible at full scale in the FX-adjusted real yield chart.
- **Real yields** are computed monthly and restricted to the study window (August 2024 – May 2026); the first months of each series are dropped while the 3-month moving averages initialize.

---

## Dependencies

Key libraries (full list in `requirements.txt`):

- `requests` — HTTP scraping
- `beautifulsoup4` + `lxml` — HTML parsing
- `pdfplumber` — PDF table extraction
- `pandas` — Data manipulation and CSV I/O
- `matplotlib` — Chart generation

---

## Notes on AI Assistance

An AI assistant was used to help with some pandas DataFrame manipulation and debugging. The project structure, scraping logic, and parsing code are the author's own.
