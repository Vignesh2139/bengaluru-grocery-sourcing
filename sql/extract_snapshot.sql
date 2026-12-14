-- Import only the agreed Karnataka markets. The archive uses both plain
-- market names and an APMC suffix; retain the published names for the audit.
COPY (
  SELECT State AS source_state, District AS source_district, Market AS source_market,
         Commodity AS vegetable, Variety AS variety, Grade AS grade,
         Arrival_Date AS arrival_date, Min_Price AS min_inr_per_quintal,
         Max_Price AS max_inr_per_quintal, Modal_Price AS modal_inr_per_quintal
  FROM read_parquet(getvariable('archive'))
  WHERE State = 'Karnataka'
    AND regexp_replace(Market, ' APMC$', '') IN
       (SELECT source_market FROM read_csv_auto('data/markets.csv'))
    AND Commodity IN ('Tomato', 'Onion', 'Potato')
    AND Arrival_Date BETWEEN DATE '2025-01-01' AND DATE '2025-12-31'
  ORDER BY Commodity, Arrival_Date, Market, Variety, Grade, Modal_Price
) TO 'data/source_agmarknet_2025.csv' (HEADER, DELIMITER ',');
