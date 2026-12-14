"""Flatten an offline dashboard's price records for Tableau's text-file connection."""
from argparse import ArgumentParser
from collections import defaultdict
import csv
from html.parser import HTMLParser
import json
from pathlib import Path


class Dataset(HTMLParser):
    """Read only the dashboard's embedded JSON, not its executable script."""
    def __init__(self):
        super().__init__()
        self.reading = False
        self.parts = []

    def handle_starttag(self, tag, attrs):
        self.reading = tag == "script" and dict(attrs).get("id") == "dataset"

    def handle_endtag(self, tag):
        if tag == "script":
            self.reading = False

    def handle_data(self, data):
        if self.reading:
            self.parts.append(data)


def export(html, output):
    parser = Dataset()
    parser.feed(html.read_text(encoding="utf-8"))
    dataset = json.loads("".join(parser.parts))
    markets = {
        m["market"]: m for m in dataset["markets"]
        if m.get("transport") is not None and float(m["transport"]) >= 0
    }
    quotes = defaultdict(set)
    for p in dataset["prices"]:
        if p["market"] not in markets or float(p["price"]) <= 0:
            continue
        key = (p["date"], p["vegetable"], p["variety"], p["grade"], p["market"])
        quotes[key].add(float(p["price"]))
    fields = ["date", "vegetable", "variety", "grade", "market", "district", "price_inr_kg",
              "transport_inr_trip", "local_benchmark", "vehicle_capacity_kg", "destination"]
    with output.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(fields)
        for (date, vegetable, variety, grade, market), prices in sorted(quotes.items()):
            # Ignore conflicting quotes, like the dashboard, rather than picking one arbitrarily.
            if len(prices) == 1:
                m = markets[market]
                benchmark = dataset.get("baselineByVegetable", {}).get(vegetable)
                is_local = (market == benchmark) if benchmark else bool(m.get("baseline"))
                writer.writerow([date, vegetable, variety, grade, market, m["district"],
                                 next(iter(prices)), m["transport"], is_local,
                                 dataset["capacity"], dataset["destination"]])


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("html", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    export(args.html, args.output)
