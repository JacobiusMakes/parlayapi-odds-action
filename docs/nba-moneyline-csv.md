# Can two CSV rows price both sides of an NBA game?

The fictional Harbor Owls are −120 and the Valley Foxes are +105. Your model needs both teams priced together in one book’s moneyline market. The v2 odds action exports two CSV rows. Can your model use them as a pair?

Look at the first and third rows of this replay. In both cases the event, book, market key, team names and prices are identical. The first JSON input puts both outcomes in one market object. The third puts them in two separate market objects at the same book. The CSV exporter flattens both inputs to **the same bytes**. Only the first input meets the starter’s pairing rule.

| Fictional input | Events | CSV outcomes | Supplied prices | JSON starter |
| --- | ---: | ---: | ---: | --- |
| Both teams in one market | 1 | 2 | 2 | `ready` |
| One team per book | 1 | 2 | 2 | `incomplete` |
| One team per market at the same book | 1 | 2 | 2 | `incomplete` |
| Two teams, one missing price | 1 | 2 | 1 | `incomplete` |
| Empty board | 0 | 0 | 0 | `empty` |

The starter prints `ready` when at least one NBA moneyline market contains valid American prices for both named teams. In a multi-game board, evaluate each game you intend to use. The check makes no assessment of quote age. A missing price stays blank in CSV. An empty event array produces a CSV header with zero outcome rows.

## Reproduce the pair

From a clone of this repository, run the following with Python 3.10 or newer. The replay reads the [fictional fixture](../starter/fictional-nba.json) and uses the action’s CSV exporter and the starter’s JSON classifier. It needs no account or API key.

```sh
python3 -m examples.moneyline_replay
python3 -m examples.moneyline_replay --json split-markets
```

To compare the exports directly, run this block from the same directory. In this example Python compares every CSV byte and prints `True`.

```sh
python3 - <<'PY'
import subprocess
import sys

def export(case):
    return subprocess.check_output(
        [sys.executable, "-m", "examples.moneyline_replay", "--csv", case]
    )

print(export("paired") == export("split-markets"))
PY
```

## Choose an input for your model

Use JSON when the model needs to prove both selections appeared together in a single source market. Keep the event, bookmaker and nested market together while validating the outcomes. Use CSV for work at the individual-outcome level, such as counting rows with a supplied price.

[Run the JSON starter in a private research repository](../starter/README.md#run-once-on-your-private-repository) or [inspect the replay code](../examples/moneyline_replay.py).
