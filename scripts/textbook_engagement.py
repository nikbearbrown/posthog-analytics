"""Report on pre-aggregated textbook visits; never accepts raw events."""
import argparse
import datetime
import json
import math
import re
from pathlib import Path

MOVES = ("next", "skip_forward", "back", "same_page", "unclassified")
METHODS = ("posthog_duration", "next_page_proxy", "active_visible")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def count(n):
    require(type(n) is int and n >= 0, "Expected a nonnegative count")
    return n


def keys(obj, expected):
    require(isinstance(obj, dict) and set(obj) == set(expected), "Unexpected or missing fields")


def identifier(value):
    require(isinstance(value, str) and re.fullmatch(r"[a-z][a-z0-9-]{0,63}", value),
            "Use a stable lowercase slug; no URLs or identifiers of people")
    return value


def report(data, k=10):
    require(type(k) is int and k >= 10, "Minimum cell must be at least 10")
    keys(data, ("dataset", "book_id", "start", "end_exclusive", "complete", "duration_cap_seconds",
                "moves", "pages"))
    require(data["dataset"] in ("synthetic", "posthog"), "Unknown dataset kind")
    book = identifier(data["book_id"])
    start, end = (datetime.date.fromisoformat(data[key]) for key in ("start", "end_exclusive"))
    require(start < end and type(data["complete"]) is bool, "Invalid UTC window")
    cap = count(data["duration_cap_seconds"])
    require(cap > 0, "Duration cutoff must be positive")
    keys(data["moves"], MOVES)
    movement = {m: count(data["moves"][m]) for m in MOVES}
    total = sum(movement.values())
    allow_moves = data["complete"] and total >= k and all(v == 0 or v >= k for v in movement.values())
    navigation = {"status": ("reported" if allow_moves else
                             "withheld" if data["complete"] else "incomplete"),
                  "denominator": total if allow_moves else None,
                  "moves": {m: {"count": v, "share": v / total} for m, v in movement.items()}
                  if allow_moves else None}
    require(isinstance(data["pages"], list), "Expected a list of page aggregates")
    pages = []
    seen = set()
    elapsed = {}
    for row in data["pages"]:
        keys(row, ("page_id", "method", "visits", "timed_visits", "median_seconds"))
        page, method = identifier(row["page_id"]), row["method"]
        require(method in METHODS and (page, method) not in seen, "Invalid or duplicate page/method")
        seen.add((page, method))
        visits, timed = count(row["visits"]), count(row["timed_visits"])
        median = row["median_seconds"]
        require(timed <= visits, "Timed visits cannot exceed all visits")
        require((timed == 0 and median is None) or
                (timed > 0 and type(median) in (float, int) and math.isfinite(median) and 0 <= median <= cap),
                "Median must be valid, within cutoff, and absent if no visits were timed")
        if method != "active_visible":
            elapsed.setdefault(page, []).append((visits, timed))
        allow = data["complete"] and timed >= k and (visits == timed or visits - timed >= k)
        pages.append({"page_id": page, "method": method,
                      "status": "reported" if allow else "withheld" if data["complete"] else "incomplete",
                      "visits": visits if allow else None, "timed_visits": timed if allow else None,
                      "coverage": timed / visits if allow else None, "median_seconds": median if allow else None})
    protected = set()
    for page, rows in elapsed.items():
        if len(rows) == 2:
            (visits, sdk), (proxy_visits, proxy) = rows
            require(visits == proxy_visits, "Elapsed methods must share the page visit denominator")
            require(sdk + proxy <= visits, "Disjoint elapsed timings exceed all page visits")
            if 0 < visits - sdk - proxy < k:
                protected.add(page)
    for p in pages:
        if p["page_id"] in protected and p["method"] != "active_visible" and p["status"] == "reported":
            p.update(status="withheld", visits=None, timed_visits=None, coverage=None, median_seconds=None)
    return {"dataset": data["dataset"], "book_id": book, "start": str(start), "end_exclusive": str(end),
            "minimum_cell": k, "duration_cap_seconds": cap, "navigation": navigation, "pages": pages}


def markdown(result):
    nav = result["navigation"]
    lines = ["# Textbook engagement", "",
             f'{result["book_id"]} | {result["start"]} to {result["end_exclusive"]} (exclusive, UTC)',
             f'Dataset: {result["dataset"]} | minimum cell: {result["minimum_cell"]}', "",
             "## Page-to-page movement", "", f'Status: {nav["status"]}', ""]
    if nav["moves"] is not None:
        lines += [f'Denominator: {nav["denominator"]} within-session transitions, including unclassified.', "",
                  "| Move | Count | Share |", "| --- | ---: | ---: |"]
        lines += [f'| {m} | {v["count"]} | {v["share"]:.1%} |' for m, v in nav["moves"].items()]
    lines += ["", "## Time on page", "",
              f'Durations above {result["duration_cap_seconds"]} seconds excluded before aggregation.',
              "Methods are separate. Elapsed or visible time does not establish active reading.", "",
              "| Page | Method | Median seconds | Timed / visits | Coverage |",
              "| --- | --- | ---: | ---: | ---: |"]
    for p in result["pages"]:
        end = (f'{p["median_seconds"]:g} | {p["timed_visits"]} / {p["visits"]} | {p["coverage"]:.1%}'
               if p["status"] == "reported" else f'{p["status"]} | — | —')
        lines.append(f'| {p["page_id"]} | {p["method"]} | {end} |')
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--minimum-cell", type=int, default=10)
    args = parser.parse_args()
    try:
        result = report(json.loads(args.input.read_text(encoding="utf-8")), args.minimum_cell)
    except (ValueError, TypeError, OSError) as exc:
        parser.exit(2, f"Invalid aggregate input: {exc}\n")
    try:
        args.output.mkdir(parents=True, exist_ok=False)
    except OSError as exc:
        parser.exit(2, f"Cannot create a new output directory: {exc}\n")
    (args.output / "textbook-engagement.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    (args.output / "textbook-engagement.md").write_text(markdown(result), encoding="utf-8")


if __name__ == "__main__":
    main()
