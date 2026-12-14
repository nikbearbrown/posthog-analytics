"""Generate local, disclosure-reviewed reports from aggregate PostHog observations."""
import argparse
from datetime import date
import html
import json
from pathlib import Path
import re

METRICS = {
    "active_users": ("Observed active users", "count", "people"),
    "activated_users": ("Activation", "rate", "people"),
    "funnel_completion": ("Funnel completion", "rate", "people"),
    "returning_users": ("Return rate", "rate", "people"),
    "sessions": ("Observed sessions", "count", "sessions"),
    "events": ("Observed events", "count", "events"),
    "known_event_share": ("Recognized event share", "rate", "events"),
    "identified_user_share": ("Identified user share", "rate", "people"),
}
MEASUREMENT = {"known_event_share", "identified_user_share"}
OKABE_ITO = {"engagement": "#0072B2", "measurement": "#009E73", "ink": "#000000"}

def check(ok, msg):
    if not ok:
        raise ValueError(msg)

def fields(obj, names):
    check(type(obj) is dict and set(obj) == set(names.split()), "unexpected fields")

def iso(value):
    check(type(value) is str and re.fullmatch(r"\d{4}-\d{2}-\d{2}", value), "expected ISO date")
    return date.fromisoformat(value)

def valid_count(value):
    return type(value) is int and 0 <= value <= 10**12

def unique(pairs):
    result = dict(pairs)
    check(len(pairs) == len(result), "duplicate JSON keys")
    return result

def load(path):
    with path.open("rb") as f:
        data = f.read(2_000_001)
    check(len(data) <= 2_000_000, "aggregate file too large")
    return json.loads(data, object_pairs_hook=unique)

def analyze(data, k):
    check(type(k) is int and k >= 5, "minimum cell threshold is 5")
    fields(data, "schema_version dataset as_of time_basis series")
    check(data["schema_version"] == "1.0" and data["time_basis"] == "UTC", "unsupported export version or time basis")
    check(data["dataset"] in ("synthetic", "posthog"), "unknown dataset source")
    as_of = iso(data["as_of"])
    report = {key: data[key] for key in ("schema_version", "dataset", "as_of", "time_basis")}
    report.update(threshold=k, series=[])
    check(type(data["series"]) is list and 0 < len(data["series"]) <= 8, "invalid series list")
    seen = set()
    for series in data["series"]:
        fields(series, "metric windows")
        key = series["metric"]
        check(type(key) is str and key in METRICS and key not in seen, "unknown or duplicate metric")
        seen.add(key)
        name, kind, unit = METRICS[key]
        check(type(series["windows"]) is list and 0 < len(series["windows"]) <= 104, "invalid window list")
        windows = []
        for row in series["windows"]:
            fields(row, "start end_exclusive " + ("numerator denominator" if kind == "rate" else "value"))
            start, end = iso(row["start"]), iso(row["end_exclusive"])
            check(start < end, "window must have positive duration")
            w = {"start": row["start"], "end_exclusive": row["end_exclusive"]}
            if kind == "rate":
                n, d = row["numerator"], row["denominator"]
                check(valid_count(n) and valid_count(d) and n <= d, "invalid rate counts")
                small = min(n, d - n) < k
            else:
                v = row["value"]
                check(valid_count(v), "invalid count")
                small = v < k
            w["status"] = "incomplete" if end > as_of else "withheld" if small else "shown"
            if w["status"] == "shown":
                if kind == "rate":
                    w.update(numerator=n, denominator=d, rate_pct=round(100*n/d, 2))
                else:
                    w["value"] = v
            windows.append(w)
        windows.sort(key=lambda w: (w["start"], w["end_exclusive"]))
        check(all(a["end_exclusive"] <= b["start"] for a,b in zip(windows,windows[1:])), "overlapping windows")
        report["series"].append(dict(metric=key, name=name, kind=kind, unit=unit, windows=windows))
    hidden = [w for s in report["series"] for w in s["windows"] if w["status"] == "withheld"]
    for series in report["series"]:
        for w in series["windows"]:
            if w["status"] == "shown" and any(w["start"] < h["end_exclusive"] and h["start"] < w["end_exclusive"] for h in hidden):
                for key in ("numerator", "denominator", "rate_pct", "value"):
                    w.pop(key, None)
                w["status"] = "withheld"
    return report

def label(series, w):
    if w["status"] != "shown":
        return w["status"].capitalize()
    if series["kind"] == "rate":
        return f'{w["rate_pct"]:.1f}% ({w["numerator"]:,}/{w["denominator"]:,} {series["unit"]})'
    return f'{w["value"]:,} {series["unit"]}'

def latest(s):
    windows = [w for w in s["windows"] if w["status"] != "incomplete"]
    if not windows:
        return "No completed window."
    b = windows[-1]
    text = label(s, b) + " in the latest completed window."
    if len(windows) >= 2:
        a = windows[-2]
        if a["status"] == b["status"] == "shown":
            equal_duration = iso(a["end_exclusive"]) - iso(a["start"]) == iso(b["end_exclusive"]) - iso(b["start"])
            if equal_duration and a["end_exclusive"] == b["start"]:
                v = "rate_pct" if s["kind"] == "rate" else "value"
                unit = " percentage points" if v == "rate_pct" else " " + s["unit"]
                text += f' Change vs. preceding window: {b[v]-a[v]:+,.1f}{unit}.'
    return text

def chart(s):
    name = html.escape(s["name"])
    h = 62 + 29 * len(s["windows"])
    scale = 100 if s["kind"] == "rate" else max([1] + [w.get("value", 0) for w in s["windows"]])
    color = OKABE_ITO["measurement" if s["metric"] in MEASUREMENT else "engagement"]
    ink = OKABE_ITO["ink"]
    lines = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 {h}" role="img" aria-label="{name} by period">',
             f'<defs><pattern id="withheld" width="5" height="5" patternUnits="userSpaceOnUse"><path d="M -1 1 L 1 -1 M 0 5 L 5 0 M 4 6 L 6 4" stroke="{ink}" stroke-width="1"/></pattern></defs>',
             '<rect width="100%" height="100%" fill="white"/>',
             f'<text x="15" y="30" font-family="sans-serif" font-size="22">{name}</text>']
    for i, w in enumerate(s["windows"]):
        y = 51 + 29*i
        value = w.get("rate_pct", w.get("value"))
        lines.append(f'<text x="15" y="{y+14}" font-family="monospace" font-size="14">{w["start"]}</text>')
        if value is not None:
            lines.append(f'<rect x="145" y="{y}" width="{450*value/scale:.1f}" height="18" fill="{color}"/>')
        elif w["status"] == "withheld":
            lines.append(f'<rect x="145" y="{y}" width="18" height="18" fill="url(#withheld)" stroke="{ink}"/>')
        lines.append(f'<text x="606" y="{y+14}" font-family="sans-serif" font-size="14">{html.escape(label(s,w))}</text>')
    return "\n".join(lines + ["</svg>"])

def markdown(report):
    dataset = "Synthetic teaching example" if report["dataset"] == "synthetic" else "Observed PostHog aggregates"
    lines = ["# PostHog analytics report", "", f"**{dataset}** | As of {report['as_of']} UTC.", ""]
    for name, summary, is_measurement in (
        ("What learners did", "PostHog describes activity of observed book users, not course enrollment or proof of learning.", False),
        ("How reliably we measured it", "Telemetry coverage and consistency affect interpretation. Supabase totals are separate.", True),
    ):
        lines += [f"## {name}", "", summary, ""]
        metrics = [s for s in report["series"] if (s["metric"] in MEASUREMENT) == is_measurement]
        lines += ["**Executive summary:** " + (" ".join(f"{s['name']}: {latest(s)}" for s in metrics) or "No relevant metrics were supplied."), ""]
        for s in metrics:
            lines += [f"### {s['name']}", "", f"![{s['name']} by UTC window](charts/{s['metric'].replace('_','-')}.svg)", "",
                      "| From UTC | To UTC (exclusive) | Result |", "| --- | --- | --- |"]
            lines += [f"| {w['start']} | {w['end_exclusive']} | {label(s,w)} |" for w in s["windows"]]
            lines += [""]
    lines += ["## Conclusion and ranked recommendations", "",
              "The figures describe observed behavior and can suggest what to investigate. They do not establish cause and effect.", "",
              "1. Confirm that event definitions and telemetry coverage are stable. See [How reliably we measured it](#how-reliably-we-measured-it).",
              "2. If the activation or completion evidence warrants it, find a weak funnel step and test one change. See [What learners did](#what-learners-did).",
              "3. Re-run after another comparable completed period. Do not report participation without an authorized eligible cohort denominator.", "",
              f"Cells and rate complements below {report['threshold']} are withheld, together with outputs in overlapping windows. Review other sources and prior releases for differencing risk before sharing.", ""]
    return "\n".join(lines)

def run(source, output, k=10):
    report = analyze(load(source), k)
    output.mkdir(parents=True, exist_ok=False)
    (output/"charts").mkdir()
    for s in report["series"]:
        (output/"charts"/(s["metric"].replace("_","-")+".svg")).write_text(chart(s), encoding="utf-8")
    (output/"report.md").write_text(markdown(report), encoding="utf-8")
    (output/"report.json").write_text(json.dumps(report, indent=2)+"\n", encoding="utf-8")

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input", type=Path, default=Path(__file__).resolve().parents[1]/"examples"/"synthetic-aggregates.json")
    p.add_argument("--output", type=Path, required=True, help="New report directory")
    p.add_argument("--minimum-cell", type=int, default=10)
    args = p.parse_args()
    try:
        run(args.input, args.output, args.minimum_cell)
    except (ValueError, OSError, RecursionError) as exc:
        p.exit(2, f"Report generation failed ({type(exc).__name__}). Check aggregate contract and output path.\n")

