"""Rebuild the local dashboard and Tableau-ready analysis files from the included snapshot."""
import argparse
import json
import os
from pathlib import Path
import duckdb

ROOT = Path(__file__).resolve().parent
os.chdir(ROOT)
EXPORTS = {
    "tableau_market_prices": "SELECT * FROM clean_prices ORDER BY vegetable,variety,grade,price_date,market",
    "coverage": """SELECT vegetable,variety,grade,market,count(*) AS reported_days,
                 min(price_date) AS first_date,max(price_date) AS last_date
                 FROM clean_prices GROUP BY ALL ORDER BY vegetable,variety,grade,market""",
    "historical_comparison": """SELECT * FROM historical_comparison
                                ORDER BY vegetable,variety,grade,quantity_kg,price_date""",
    "savings_summary": """SELECT vegetable,variety,grade,quantity_kg,
                          count(*) AS comparable_days,
                          count(*) FILTER (WHERE simulated_saving_inr>0) AS days_alternative_cheaper,
                          count(*) FILTER (WHERE simulated_saving_inr=0) AS days_no_saving,
                          round(avg(simulated_saving_inr),2) AS mean_simulated_saving_inr,
                          round(median(simulated_saving_inr),2) AS median_simulated_saving_inr
                          FROM historical_comparison GROUP BY ALL
                          ORDER BY vegetable,variety,grade,quantity_kg""",
    "break_even": "SELECT * FROM crossover ORDER BY vegetable,variety,grade,price_date,market",
    "quality_counts": """SELECT quality_status AS check_name,count(*) AS row_count FROM source_checked GROUP BY ALL
                        UNION ALL SELECT 'conflicting valid quote groups',count(*) FROM quote_groups WHERE quote_count>1
                        UNION ALL SELECT 'dashboard records',count(*) FROM clean_prices ORDER BY check_name""",
}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, help="Optional original annual Parquet to re-extract the included source CSV.")
    args = parser.parse_args()
    db = duckdb.connect()
    if args.archive:
        db.execute("SET VARIABLE archive = ?", [str(args.archive.resolve())])
        db.execute(Path("sql/extract_snapshot.sql").read_text(encoding="utf-8"))
    for file in ["sql/01_clean.sql", "sql/02_analysis.sql"]:
        db.execute(Path(file).read_text(encoding="utf-8"))
    for name, sql in EXPORTS.items():
        db.execute(f"COPY ({sql}) TO 'data/{name}.csv' (HEADER, DELIMITER ',')")
    assert db.execute("SELECT count(*) FROM clean_prices").fetchone()[0] > 0
    assert not db.execute("""SELECT 1 FROM clean_prices GROUP BY price_date,market,vegetable,variety,grade
                             HAVING count(*) > 1 LIMIT 1""").fetchall()
    assert not db.execute("""SELECT 1 FROM historical_comparison
                             WHERE local_inr IS NULL OR market_count<2 OR simulated_saving_inr<0 LIMIT 1""").fetchall()
    rows = db.execute(EXPORTS["tableau_market_prices"]).fetchall()
    markets = db.execute("SELECT market,district,transport_inr FROM market_config ORDER BY market").fetchall()
    baselines = db.execute("SELECT DISTINCT vegetable,baseline_market FROM series_config ORDER BY vegetable,baseline_market").fetchall()
    assert len(dict(baselines)) == len(baselines)
    payload = {
        "prices": [dict(date=str(dt),market=m,district=d,vegetable=v,variety=var,grade=g,price=float(p))
                   for dt,m,d,v,var,g,p,_,_ in rows],
        "markets": [dict(market=m,district=d,transport=t) for m,d,t in markets],
        "baselineByVegetable": dict(baselines),
        "destination": "Majestic, Bengaluru",
        "capacity": 500,
    }
    template = Path("dashboard/template.html")
    if template.exists():
        data = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).replace("<", r"\u003c")
        Path("OPEN_DASHBOARD.html").write_text(template.read_text(encoding="utf-8").replace("__GROCERY_DATA__", data), encoding="utf-8")
    print(f"Verified {len(rows):,} dashboard records across {len(markets)} markets.")
    
if __name__ == "__main__":
    main()
