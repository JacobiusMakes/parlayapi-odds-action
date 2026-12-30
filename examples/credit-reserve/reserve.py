"""A one-credit NBA example. The default rehearsal never opens a connection."""

import http.client
import json
import os
import re
import sys

RESERVE = 200
COST = 1  # One h2h market in one US region. Revisit before changing the request.


def decision(balance):
    if type(balance) is not int or balance < 0:
        raise ValueError
    return "fetch" if balance >= RESERVE + COST else "skip"


def distinct(pairs):
    result = dict(pairs)
    if len(pairs) != len(result):
        raise ValueError
    return result


def get_object(host, path, auth):
    client = http.client.HTTPSConnection(host, timeout=10)
    try:
        client.request("GET", path, headers={
            "Accept": "application/json",
            "User-Agent": "private-nba-example",
            **auth,
        })
        response = client.getresponse()
        if response.status != 200:
            raise ValueError
        size = response.length
        raw = response.read(524289)
        if len(raw) > 524288 or (size is not None and len(raw) != size):
            raise ValueError
        obj = json.loads(raw, object_pairs_hook=distinct)
        if not isinstance(obj, dict):
            raise ValueError
        return obj
    finally:
        client.close()


def check(env):
    repo = env["GITHUB_REPOSITORY"]
    if env["GITHUB_SERVER_URL"] != "https://github.com" or not re.fullmatch(
        r"[a-zA-Z0-9-]{1,39}/[a-zA-Z0-9_.-]{1,100}", repo
    ) or repo.split("/")[1] in (".", ".."):
        raise ValueError
    key, token = env["PARLAY_API_KEY"], env["GH_TOKEN"]
    if any(not re.fullmatch(r"[A-Za-z0-9_.-]{1,512}", v) for v in (key, token)):
        raise ValueError
    info = get_object("api.github.com", "/repos/" + repo, {"Authorization": "Bearer " + token})
    if info.get("full_name") != repo or info.get("private") is not True or info.get("visibility") != "private":
        raise ValueError
    usage = get_object("parlay-api.com", "/v1/usage", {"X-API-Key": key})
    return decision(usage["credits_remaining"])


def main(args):
    if not args:
        for balance in (199, 200, 201):
            print(f"Fictional balance {balance} -> {decision(balance)}")
        return
    if args != ["--check"]:
        raise SystemExit("Run without arguments for an offline rehearsal.")
    try:
        result = check(os.environ)
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as out:
            out.write(f"decision={result}\n")
    except Exception:
        raise SystemExit("Check failed. Verify private repository access and API usage before retrying.") from None
    if result == "skip":
        print("Skipped the NBA request to protect the reserve.")


if __name__ == "__main__":
    main(sys.argv[1:])
