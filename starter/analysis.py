"""Classify the NBA moneyline input from the private fetch action."""

import json
import math
import sys
from pathlib import Path


def has_pair(market, teams):
    if market["key"] != "h2h":
        return False
    outcomes = market["outcomes"]
    if len(outcomes) != 2 or {outcome["name"] for outcome in outcomes} != teams:
        return False
    prices = [outcome.get("price") for outcome in outcomes]
    return all(type(p) in (int, float) and math.isfinite(p) and abs(p) >= 100 for p in prices)


def classify(events):
    if not isinstance(events, list):
        raise ValueError("Expected an event array.")
    if not events:
        return "empty"
    ready = False
    for event in events:
        teams = {event["home_team"], event["away_team"]}
        if event["sport_key"] != "basketball_nba" or len(teams) != 2 or not all(
            isinstance(name, str) and name.strip() for name in teams
        ):
            raise ValueError("Unexpected event identity.")
        if not isinstance(event["bookmakers"], list):
            raise ValueError("Expected bookmakers.")
        for book in event["bookmakers"]:
            if not isinstance(book["key"], str) or not book["key"].strip():
                raise ValueError("Expected a bookmaker identity.")
            for market in book["markets"]:
                if has_pair(market, teams):
                    ready = True
    return "ready" if ready else "incomplete"


def main():
    if len(sys.argv) != 2:
        sys.exit("Usage: python3 analysis.py ODDS_FILE")
    try:
        result = classify(json.loads(Path(sys.argv[1]).read_bytes()))
    except (OSError, ValueError, TypeError, KeyError, OverflowError, AttributeError):
        sys.exit("Could not read the NBA moneyline input.")
    print(result)


if __name__ == "__main__":
    main()
