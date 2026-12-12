"""Cache the public NewsHub growth ranking. No X credentials or paid lookups."""
from datetime import date
from http.client import HTTPException
import json
import math
from pathlib import Path
import re
from urllib.request import Request, urlopen

from collect import write_json

ENDPOINT = "https://wqu.guru/api/public/rank"
OUTPUT = Path(__file__).resolve().parents[1] / "site/data/rank.json"


def fetch():
    request = Request(ENDPOINT, headers={"User-Agent": "ZhiXinRank/1.0 (+https://aptx.dev/rank/)"})
    with urlopen(request, timeout=15) as response:
        return json.loads(response.read(4_000_000))


def normalize(payload):
    start = date.fromisoformat(payload["windowStart"])
    end = date.fromisoformat(payload["windowEnd"])
    days = payload["days"]
    if not (type(days) is int and 1 <= days <= (end - start).days + 1 <= 7):
        raise ValueError("Invalid observation window")
    rows = payload["rise"]
    if not rows or len(rows) != payload["tiers"]["all"]:
        raise ValueError("Missing or incomplete ranking")

    seen = set()
    result = []
    for row in rows:
        username = row["username"]
        followers, gained, pct = row["followers"], row["gained"], row["pct"]
        if not re.fullmatch(r"[a-zA-Z0-9_]{1,15}", username) or username.lower() in seen:
            raise ValueError("Invalid or duplicate creator")
        seen.add(username.lower())
        if not (type(followers) is int and 0 <= followers < 1_000_000
                and type(gained) is int and gained >= 1000
                and type(pct) in (float, int) and math.isfinite(pct)
                and type(row["approx"]) is bool):
            raise ValueError("Invalid growth metrics")
        spark = row.get("spark") or []
        if not isinstance(spark, list) or any(type(v) is not int or v < 0 for v in spark):
            raise ValueError("Invalid follower history")
        avatar = row.get("avatar", "")
        item = dict(username=username, name=row["name"] or username, followers=followers,
                    gained=gained, pct=pct, approx=row["approx"], spark=spark[-30:],
                    tier="small" if followers < 10_000 else "mid" if followers < 100_000 else "large")
        if re.fullmatch(r"/og/rank/avatar/[a-zA-Z0-9_]{1,15}\.jpg", avatar):
            item["avatar"] = avatar
        # Never present a previous appearance's summary as this week's news.
        if row.get("summaryAt") and start <= date.fromisoformat(row["summaryAt"]) <= end:
            item.update(title=row["title"], summary=row["summary"], summaryAt=row["summaryAt"])
        result.append(item)
    result.sort(key=lambda item: -item["gained"])
    return dict(windowStart=start.isoformat(), windowEnd=end.isoformat(), days=days, rise=result)


def refresh(path=OUTPUT, request=fetch):
    try:
        snapshot = normalize(request())
        if path.exists():
            previous = json.loads(path.read_text())
            if snapshot["windowEnd"] < previous["windowEnd"]:
                raise ValueError("Older observation window")
            if snapshot == previous:
                return
        write_json(path, snapshot)
        print("X growth ranking:", snapshot["windowEnd"], len(snapshot["rise"]))
    except (HTTPException, OSError, ValueError, TypeError, KeyError, OverflowError, AttributeError) as error:
        print(f"::warning::Rank update failed ({type(error).__name__}), keeping last snapshot")


if __name__ == "__main__":
    refresh()
