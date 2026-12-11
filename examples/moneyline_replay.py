"""Replay fictional NBA moneyline records through the v2 CSV exporter and JSON starter."""

import argparse
import copy
import csv
import io
import json
import sys
from pathlib import Path

from fetch_odds import csv_bytes, validate_events
from starter.analysis import classify


FIXTURE = Path(__file__).resolve().parents[1] / "starter" / "fictional-nba.json"
HEADER = "| Fictional input | Events | CSV outcomes | Supplied prices | JSON starter |"


def scenarios():
    paired = json.loads(FIXTURE.read_text(encoding="utf-8"))

    split_books = copy.deepcopy(paired)
    first_book = split_books[0]["bookmakers"][0]
    second_book = copy.deepcopy(first_book)
    second_book.update(key="fictional_second_book", title="Second Fictional Book")
    first_book["markets"][0]["outcomes"].pop()
    second_book["markets"][0]["outcomes"].pop(0)
    split_books[0]["bookmakers"].append(second_book)

    split_markets = copy.deepcopy(paired)
    markets = split_markets[0]["bookmakers"][0]["markets"]
    second_market = copy.deepcopy(markets[0])
    markets[0]["outcomes"].pop()
    second_market["outcomes"].pop(0)
    markets.append(second_market)

    missing_price = copy.deepcopy(paired)
    missing_price[0]["bookmakers"][0]["markets"][0]["outcomes"][1]["price"] = None

    return [
        ("paired", "Both teams in one market", paired),
        ("split-books", "One team per book", split_books),
        ("split-markets", "One team per market at the same book", split_markets),
        ("missing-price", "Two teams, one missing price", missing_price),
        ("empty", "Empty board", []),
    ]


def render(cases):
    lines = [HEADER, "| --- | ---: | ---: | ---: | --- |"]
    for _, label, events in cases:
        validate_events(events, {"sport": "basketball_nba", "markets": "h2h"})
        rows = list(csv.DictReader(io.StringIO(csv_bytes(events).decode("utf-8"))))
        priced = sum(row["price"] != "" for row in rows)
        lines.append(f"| {label} | {len(events)} | {len(rows)} | {priced} | `{classify(events)}` |")
    return "\n".join(lines)


def main():
    cases = scenarios()
    inputs = {key: events for key, _, events in cases}
    parser = argparse.ArgumentParser(description=__doc__)
    formats = parser.add_mutually_exclusive_group()
    formats.add_argument("--csv", choices=inputs, help="write the fictional v2 CSV to stdout")
    formats.add_argument("--json", choices=inputs, help="write the fictional source JSON to stdout")
    args = parser.parse_args()
    if args.csv:
        sys.stdout.buffer.write(csv_bytes(inputs[args.csv]))
    elif args.json:
        print(json.dumps(inputs[args.json], indent=2))
    else:
        print(render(cases))


if __name__ == "__main__":
    main()
