# Keep the last 200 credits for game day

Your model needs one NBA game priced on both sides at the same book. You also want to keep 200 credits available for later. Should today's job call the odds API when the account has exactly 200 left?

## Try the boundary offline

From a clone of this repository, run these commands with Python 3.10 or newer. Both use fictional inputs. Neither needs an account.

```sh
python3 -I examples/credit-reserve/reserve.py
python3 -I starter/analysis.py starter/fictional-nba.json
```

The first command prints the three decisions below. The second prints `ready` because one bookmaker quoted both teams in the same Harbor Owls moneyline. The job can afford a request at 201. Whether it finds a usable pair is a separate question.

```text
Fictional balance 199 -> skip
Fictional balance 200 -> skip
Fictional balance 201 -> fetch
```

The example checks one US region and one market (`h2h`) on the standard NBA odds route. That costs one credit for the whole response. A request with moneylines, spreads and totals in that region would cost three. Change the cost and the check together if you change the workflow. With an unknown cost, leave the fetch disabled.

## Run once in a private GitHub.com repository

1. Put [reserve.py](reserve.py) and [analysis.py](../../starter/analysis.py) at the repository root. Use [private-nba.yml](private-nba.yml) as `.github/workflows/private-nba.yml` **in place of** the basic workflow. Commit only reviewed files to a trusted branch.
2. Set an Actions secret named `PARLAY_API_KEY` to your own account key. Keep the key, API responses and analysis private. Check [permitted use](https://parlay-api.com/terms) and your GitHub runner allowance.
3. Under Actions, choose **NBA with a credit reserve** and run the reviewed branch manually. The job verifies private visibility before checking [account usage](https://parlay-api.com/limits#balance). The usage request costs zero credits and can start a trial tied to first use. The response may contain private account information. Only the decision is passed to the next step.
4. At 200 or less, the job skips the odds request. If the balance is unavailable, the job fails before fetching. Otherwise the pinned action checks repository privacy again, fetches once, and the analysis reports `ready`, `incomplete` or `empty`. A valid empty result can still cost a credit.

`ready` means at least one game qualifies. Check the exact event ID and quote time separately when you need a particular game. No schedule or automatic retry is enabled.

## Which monthly plan leaves room?

For 30 days of standard NBA moneylines in one region, with no other usage or retries:

- **Hourly** uses 720 credits. With 200 set aside, you need 920. [Free includes 1,000 credits per month](https://parlay-api.com/signup?utm_source=github&utm_medium=developer_tool&utm_campaign=nba_credit_reserve&utm_content=hourly).
- **Every 30 minutes** uses 1,440 credits. With the same reserve you need 1,640. [Starter has 20,000 credits for $5 per month](https://parlay-api.com/signup?tier=starter&billing_interval=month&utm_source=github&utm_medium=developer_tool&utm_campaign=nba_credit_reserve&utm_content=half_hour).

Already have a key? [Review usage and plan options](https://parlay-api.com/limits#balance). These examples estimate API credits only. GitHub Actions minutes are separate.

The balance check cannot lock credits. Another job sharing the account could spend credits between the check and the fetch. The workflow serializes its own runs within one repository. For a strict spending limit, coordinate every consumer separately.
