"""Search the public CSVs offline, using Python 3.10+."""
import argparse
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def read(name):
    with (ROOT / name).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def search(keyword, book=None):
    return [n for n in read("knowledge.csv")
            if (not book or n["book"] == book)
            and keyword.casefold() in " ".join(n.values()).casefold()]


def links(uid):
    return [e for e in read("relations.csv") if uid in (e["source"], e["target"])]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("keyword")
    parser.add_argument("--book")
    args = parser.parse_args()
    rows = search(args.keyword, args.book)
    for n in rows:
        print(n["id"], n["book"], n["theme"], n["name"])
    if len(rows) == 1:
        names = {r["id"]: r["name"] for r in read("knowledge.csv")}
        for e in links(rows[0]["id"]):
            a, b = e["source"], e["target"]
            print(a, names[a], "→", e["relation"], "→", b, names[b])
    if not rows:
        print("未找到匹配项。")

