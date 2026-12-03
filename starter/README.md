# Run a private NBA moneyline check

Start in the extracted directory. With Python 3.10 or newer, run:

```sh
python3 analysis.py fictional-nba.json
```

The fictional Owls–Foxes fixture prints `ready`. The analyzer looks for two named teams with American prices together in the same bookmaker’s NBA moneyline market. It reports only the classification. It performs no network requests.

| Output | What the runner found |
| --- | --- |
| `ready` | At least one bookmaker market contains both team prices. Other events or books can still be incomplete. |
| `empty` | The input event array is empty. |
| `incomplete` | There were events, and none contained a matching pair. |

The classification does not measure freshness. Inspect timestamps separately if your project needs them. A file or parse error exits with an error message.

## Run once on your private repository

1. Copy `analysis.py` and `.github/workflows/private-nba.yml` to the same paths at the root of your private GitHub.com repository. Commit them to its default branch.
2. Confirm access and the applicable request cost for one NBA odds request, one region and one market. [Pricing](https://parlay-api.com/pricing)
3. Add your own key to the private repository’s Actions secrets as `PARLAY_API_KEY`. [Get a key](https://parlay-api.com/signup?utm_source=github&utm_medium=developer_tool&utm_campaign=private_nba_ci&utm_content=starter)
4. Open **Actions → Private odds analysis → Run workflow**. The fetch step writes the JSON to protected runner storage, the analyzer reads it there, and the last step removes that file. Only the classification appears in the analysis step log.

The workflow runs on manual dispatch. The pinned fetch action verifies private repository visibility before requesting odds. Keep the input private and check the applicable [data-use terms](https://parlay-api.com/terms).
