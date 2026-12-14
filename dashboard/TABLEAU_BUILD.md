# Rebuild the views in Tableau Desktop Public Edition

The offline HTML is the implemented interactive dashboard. The steps below are an optional reconstruction guide, not a completed Tableau workbook. Save locally if you want to keep it private. You do not need to publish or sign in to use the HTML dashboard.

## Connect the data

In Tableau Desktop Public Edition, choose **Text file** and open `data/tableau_market_prices.csv`. Confirm that `price_date` is a Date field and that price and transport are numeric. One row is one non-conflicting modal price per date, market, vegetable, variety, and grade. Transport is an assumption, not a mandi observation.

## Build the worksheets

1. **Market ranking.** Create a numeric parameter named `Quantity kg`, default 100, step 1, minimum 1, maximum 500. Create a calculated field called **Estimated total**:
   `[Quantity kg] * [price_inr_per_kg] + [transport_inr]`.
   Put market on Rows, show wholesale price, transport, and estimated total, then sort by total ascending. Use single-select controls for reporting date, vegetable, variety, and grade. Use `MIN` for each measure if Tableau tries to aggregate; at the selected grain, there should be one record per market. On dates with fewer than two eligible markets, label the view as a quote, not a recommendation.
2. **Price history.** Put continuous reporting date on Columns, price per kg on Rows, and market on Colour. Apply the vegetable, variety, and grade controls but not the single-date selector. Use points to represent observations rather than implying a price on missing dates.
3. **Put the views together.** Show the quantity control near the ranking, where the user can see its effect. Add a note that the ranking is illustrative, uses one vehicle, and does not verify availability. Add the SQL backtest as a separate summary if you want to reproduce the full historical comparison in Tableau; do not add individual route estimates together to infer savings for a combined shopping trip.

## Historical sourcing results

To build a separate results page, connect `data/savings_summary.csv` as a new data source. Filter on vegetable, variety, grade and quantity. Display `comparable_days` and `days_alternative_cheaper` together so wins have a denominator. Use `mean_simulated_saving_inr` as an illustrative measure, not an observed financial benefit. `data/break_even.csv` also includes daily crossings against the local benchmark and the first whole-kilogram quantity that strictly lowers cost.
