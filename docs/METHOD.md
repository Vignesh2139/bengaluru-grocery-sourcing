# Method, sources and limitations

## Data and period

The government source is the Directorate of Marketing and Inspection's [AGMARKNET variety-wise mandi prices](https://data.gov.in/resource/variety-wise-daily-market-prices-data-commodity), published under the [Government Open Data License – India](https://data.gov.in/Godl). The project uses a public historical repackage by [DHIVAKARNAIDUSUNKARI](https://huggingface.co/datasets/DHIVAKARNAIDUSUNKARI/mandi-india-daily-prices-2001-2026), which credits Manas Khandelwal's [AGMARKNET compilation](https://www.kaggle.com/datasets/khandelwalmanas/daily-commodity-prices-india). I used the archive's existing daily records, not the current government snapshot, and have not independently checked every individual mandi entry against the government portal. The project is independent and not government-endorsed.

- [2025 archive used](https://huggingface.co/datasets/DHIVAKARNAIDUSUNKARI/mandi-india-daily-prices-2001-2026/blob/main/data/mandi_daily_by_year/mandi_daily_2025.parquet): 1 January to 31 December 2025 nationwide, with gaps in the selected markets.
- [2026 archive evaluated](https://huggingface.co/datasets/DHIVAKARNAIDUSUNKARI/mandi-india-daily-prices-2001-2026/blob/main/data/mandi_daily_by_year/mandi_daily_2026.parquet): the downloaded snapshot ended 21 April 2026 nationwide and had thin same-day overlaps for onion and potato in the candidate markets. The dashboard does not mix this partial 2026 period into the 2025 series. The two archive windows do not establish that newer data is unavailable anywhere.
- The five markets are Bengaluru APMC, Binny Mill APMC, Bangarpet APMC (Kolar district), Chintamani APMC (Chikkaballapur), and Ramanagara APMC. The 2025 archive uses older district labels for some markets; the display names use the market location cross-checked against [AGMARKNET's market catalogue](https://api.agmarknet.gov.in/v1/daily-price-arrival/filters). The original source labels remain in the input CSV.

Optional source reproduction: download the 2025 Parquet and run `python build.py --archive "/path/to/mandi_daily_2025.parquet"`. The build reads no network data on its own.

SHA-256 of the 2025 source Parquet used: `65a848dfc4be3f84a911e5375abfa5d67481cf547c6a9ae382932d9166bb5e93`.

## Model

1. One comparison observation is one market, reporting date, vegetable, variety and grade. Compare exact matches. Missing and conflicting quotes are not filled in. If fewer than two markets reported on a selected date, there is no winner.
2. Convert the reported modal (representative) wholesale price from INR per quintal to INR/kg. It is not a retail price or an offer to sell.
3. Model one trip, up to an assumed 500 kg: **total = quantity × wholesale price per kg + scenario transport per trip**. Modelled fares are Bengaluru APMC INR 250; Binny Mill INR 300; Bangarpet INR 850; Chintamani INR 950; Ramanagara INR 650. These figures are illustrative, not sourced quotes, and exclude handling, market fees, spoilage and return-load benefits. They are editable in `data/markets.csv` and should be replaced by comparable carrier quotes for real use. The assumed capacity is not a recommendation for a specific vehicle.
4. If a farther market has cheaper produce but higher transport, **break-even kg = extra transport / saving per kg**. At the exact threshold the two totals tie. Above it, the farther market wins if all other inputs stay fixed.
5. Historical test: for a chosen quantity, compare the best eligible market with the local market on the same date. The local benchmark is Binny Mill for tomatoes and Bengaluru APMC for onions and potatoes. Only dates with the benchmark and at least one alternative count. Report the number of days with strictly lower modelled cost, not actual transactions or avoided costs. The CSV includes the full comparable period under the base transport assumptions; the browser dashboard historical panel stops before the selected date and uses the active transport scenario. The three fare presets are illustrative, correlated scenarios. The single-winner fare margin shows how much only the cheapest market’s fare could rise before it ties the next market. These scenarios do not establish a probability of savings.

## What this does not measure

Actual market availability, price at the time of purchase, order quality, spoilage and carrier quotes are not observed. The replay assumes a buyer could see the day's published prices before choosing; it is not a predictive test, and the selection of comparable days can favor markets that report more often. Grade labels can change over time: FAQ and Local are deliberately not combined, even when the variety name is the same. A stronger follow-up would collect real carrier quotes, estimate handling/spoilage, and rerun the comparison with low, middle and high transport assumptions.
