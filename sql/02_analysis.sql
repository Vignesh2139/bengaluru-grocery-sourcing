-- Check 50, 100, 250 and 500 kg. Only compare reporting days for the same
-- crop, variety and grade. A missing price is never replaced with zero.
CREATE OR REPLACE TEMP VIEW scenario_totals AS
SELECT p.*, q.quantity_kg,
       CAST(p.price_inr_per_kg * q.quantity_kg + p.transport_inr AS DECIMAL(16,2)) AS landed_inr
FROM clean_prices p CROSS JOIN (VALUES (50), (100), (250), (500)) q(quantity_kg);

CREATE OR REPLACE TEMP VIEW historical_comparison AS
WITH compared AS (
  SELECT price_date, vegetable, variety, grade, quantity_kg,
         count(*) AS market_count,
         max(landed_inr) FILTER (WHERE market = baseline_market) AS local_inr,
         min(landed_inr) AS best_inr,
         arg_min(market, (landed_inr, market <> baseline_market, market)) AS best_market
  FROM scenario_totals
  GROUP BY ALL
)
SELECT *, local_inr - best_inr AS simulated_saving_inr
FROM compared
WHERE market_count >= 2 AND local_inr IS NOT NULL;

-- Require strict savings: an exact break-even is a tie, not a cheaper trip.
-- Crossovers are calculated only when the alternative has lower produce
-- cost but higher transport than the local benchmark.
CREATE OR REPLACE TEMP VIEW crossover AS
WITH c AS (
  SELECT p.price_date, p.vegetable, p.variety, p.grade, p.market,
         p.baseline_market,
         (p.transport_inr-b.transport_inr) /
         (b.price_inr_per_kg-p.price_inr_per_kg) AS threshold_kg
  FROM clean_prices p JOIN clean_prices b
    ON p.price_date=b.price_date AND p.vegetable=b.vegetable
   AND p.variety=b.variety AND p.grade=b.grade AND p.baseline_market=b.market
  WHERE p.market<>b.market AND p.transport_inr>b.transport_inr
    AND p.price_inr_per_kg<b.price_inr_per_kg
)
SELECT *, floor(threshold_kg)::INTEGER + 1 AS first_cheaper_whole_kg
FROM c WHERE threshold_kg<500;
