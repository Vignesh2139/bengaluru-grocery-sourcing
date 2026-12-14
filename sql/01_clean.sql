CREATE OR REPLACE TEMP VIEW market_config AS
SELECT * FROM read_csv_auto('data/markets.csv', header=true);

CREATE OR REPLACE TEMP VIEW series_config AS
SELECT * FROM read_csv_auto('data/series.csv', header=true);

-- A daily modal price is reported in INR per 100 kg. It isn't a quote.
-- Market aliases are explicit because the archive's district labels can be older.
CREATE OR REPLACE TEMP VIEW source_checked AS
SELECT CAST(s.arrival_date AS DATE) AS price_date,
       m.market, m.district, trim(s.vegetable) AS vegetable,
       trim(s.variety) AS variety, trim(s.grade) AS grade,
       CAST(s.modal_inr_per_quintal AS DECIMAL(14,2)) AS modal_inr_per_quintal,
       CASE WHEN s.modal_inr_per_quintal IS NULL OR s.modal_inr_per_quintal <= 0
              THEN 'missing or nonpositive modal price'
            WHEN s.min_inr_per_quintal > 0 AND s.modal_inr_per_quintal < s.min_inr_per_quintal
              THEN 'modal below reported minimum'
            WHEN s.max_inr_per_quintal > 0 AND s.modal_inr_per_quintal > s.max_inr_per_quintal
              THEN 'modal above reported maximum'
            ELSE 'valid' END AS quality_status
FROM read_csv_auto('data/source_agmarknet_2025.csv', header=true) s
JOIN market_config m
  ON regexp_replace(trim(s.source_market), ' APMC$', '') = m.source_market;

-- Identical quotes collapse to one. Conflicting quotes aren't averaged:
-- that would invent a price that the market didn't report.
CREATE OR REPLACE TEMP VIEW quote_groups AS
SELECT price_date, market, district, vegetable, variety, grade,
       min(modal_inr_per_quintal) AS modal_inr_per_quintal,
       count(DISTINCT modal_inr_per_quintal) AS quote_count
FROM source_checked WHERE quality_status = 'valid'
GROUP BY ALL;

CREATE OR REPLACE TEMP VIEW clean_prices AS
SELECT q.price_date, q.market, q.district, q.vegetable, q.variety, q.grade,
       CAST(q.modal_inr_per_quintal / 100 AS DECIMAL(14,4)) AS price_inr_per_kg,
       m.transport_inr, sc.baseline_market
FROM quote_groups q
JOIN market_config m USING (market)
JOIN series_config sc USING (vegetable, variety, grade)
WHERE q.quote_count = 1;
