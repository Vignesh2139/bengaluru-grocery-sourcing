# Bengaluru Grocery Sourcing

**Final Version · Business analytics case study**

[Open the live dashboard](https://vignesh2139.github.io/bengaluru-grocery-sourcing/) · [What's new](#whats-new)

## Problem

A Bengaluru grocery buyer can see a lower wholesale price in a neighbouring market and still pay more by the time the order arrives. The size of the order also changes whether the extra trip makes sense.

## Solution

This project compares tomatoes, onions, and potatoes across five Karnataka wholesale markets for delivery to **Majestic, Bengaluru**. It matches prices by date, variety, and grade, adds estimated transport, and shows the order quantity at which a farther market becomes cheaper. The dashboard makes that trade-off visible without asking the reader to recalculate it by hand.

Total delivered cost = (Wholesale price per kg × Order quantity in kg) + Estimated transport cost.

**Data:** 1,049 usable market-price observations · 5 markets · 3 vegetables · 2025 historical snapshot

![Dashboard showing reported wholesale prices and total cost for a sample tomato order](docs/dashboard-preview.png)

## What's new

- Redesigned the dashboard around the sourcing decision, with a market ranking and cost bars that separate produce from transport.
- Added a fare selector to compare base estimates with fares 25% lower or higher, and a quantity chart showing where the cheapest market changes.
- Added a coverage panel that separates reported dates from dates with enough matching prices for a comparison. The historical replay uses the chosen transport scenario and only dates before the selected reporting date.
- Added a browser demo alongside the downloadable HTML dashboard. The underlying 2025 dataset and baseline comparison are unchanged.

## What the analysis found

For the **Tomato / FAQ** series, the comparison includes 113 reporting dates with a Binny Mill price and at least one comparable alternative. The number of days an alternative was cheaper increased with the order size:

| Order size | Days an alternative cost less than Binny Mill |
|---:|---:|
| 50 kg | 10 of 113 |
| 100 kg | 65 of 113 |
| 250 kg | 98 of 113 |

These are historical comparisons based on assumed transport costs, not realised savings. The [summary CSV](data/savings_summary.csv) contains the results for all supported vegetable and grade combinations.

## Try the dashboard

1. [Open the live dashboard](https://vignesh2139.github.io/bengaluru-grocery-sourcing/) in your browser. To use it offline, download the repository ZIP, extract it, and open `OPEN_DASHBOARD.html`.
2. Choose **Tomato / FAQ** and **2 January 2025**. Binny Mill is cheaper at **50 kg**; Chintamani is cheaper at **100 kg**. Under the base fares, the two totals tie at **81.25 kg**.
3. Select **Try the tomato comparison**. For that example at **100 kg**, Chintamani leads under the base fares; Binny Mill leads when fares rise **25%**.

## Data and approach

- **Source:** [AGMARKNET variety-wise daily market prices](https://data.gov.in/resource/variety-wise-daily-market-prices-data-commodity), published by the Government of India. The [2025 Parquet archive](https://huggingface.co/datasets/DHIVAKARNAIDUSUNKARI/mandi-india-daily-prices-2001-2026/blob/main/data/mandi_daily_by_year/mandi_daily_2025.parquet) credits [Manas Khandelwal's historical compilation](https://www.kaggle.com/datasets/khandelwalmanas/daily-commodity-prices-india). Public source data is attributed under the [Government Open Data License – India](https://data.gov.in/Godl).
- **Cleaning:** Standardise market names, convert the reported modal price from INR per quintal to INR per kg, collapse identical quotes, and exclude conflicting or invalid prices. Match on reporting date, vegetable, variety, and grade. Missing prices are not filled in.
- **Cost model:** `delivered cost = quantity × price per kg + assumed transport per trip`. Transport assumptions are kept separately in [`data/markets.csv`](data/markets.csv). The calculator covers one vegetable and one illustrative vehicle load.
- **Historical comparison:** Compare the lowest eligible total cost with the Bengaluru benchmark on days both are present. This is a retrospective comparison, not a forecast or a claim about stock availability.

[Full methodology, coverage, and limitations](docs/METHOD.md)

## Tools used

| Tool | Why it was used |
|---|---|
| SQL (DuckDB) | Keeps the cleaning, date matching, and cost calculations in readable queries that run locally without database-server setup |
| Python | Runs the same SQL in one command and rebuilds the CSVs and dashboard from the source extract |
| HTML, CSS, JavaScript | Makes the quantity calculator interactive and keeps the dashboard usable offline without requiring readers to install a BI tool |

The project includes Tableau-ready data and an [optional workbook guide](dashboard/TABLEAU_BUILD.md), but the dashboard runs in a browser, not a published Tableau workbook.

## Reproduce the results

Run these commands from the project folder with Python 3 (macOS/Linux; on Windows PowerShell, use `./.venv/Scripts/Activate.ps1` instead of the activation command below):

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python build.py
```

The build reads the included 2025 source extract and rebuilds the result CSVs and offline dashboard. No API key or network access is needed after dependencies are installed.

| Path | Contents |
|---|---|
| [`sql/`](sql/) | Extraction, cleaning, cost scenarios, and break-even calculations |
| [`data/`](data/) | Source extract, transport assumptions, coverage and analysis outputs |
| [`dashboard/`](dashboard/) | Dashboard template, browser logic tests, and Tableau guide |
| [`docs/`](docs/) | Methodology and screenshot from the real dashboard |

## Scope and limitations

This project uses fixed historical prices, not live quotes. Transport is illustrative and excludes handling, spoilage, and market fees. A market is not ranked if no matching price was reported. The results compare one vegetable per trip, not a combined grocery order.
