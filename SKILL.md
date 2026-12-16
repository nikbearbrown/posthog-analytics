---
name: posthog-analytics
description: Analyze authorized aggregate PostHog data for engagement, activation, funnels, retention, textbook navigation and dwell, and instrumentation quality. Generates local reports; does not access raw events or administer PostHog.
---

# PostHog Analytics

1. Start with the synthetic fixture if access is unverified. For real data, agree on one product, time range, UTC dates, count unit, traffic exclusions, and event definitions. Use authorized aggregate insights only, and keep real artifacts out of Git and external models.
2. Normalize to the contract in README.md. Use a mature conversion and retention window. Do not infer a cohort's eligible population from PostHog or combine independent Supabase totals without a justified, authorized reconciliation.
3. Run the CLI and read the Markdown. Present what learners did (observed book users) and how reliably it was measured. Give a plain-language executive summary in both sections, chart denominators, and ranked next steps pointing to the report evidence.
4. Investigate event coverage, SDK/environment differences, identity merging, missing and duplicate events, and test traffic before explaining surprising movements. Do not confuse a change in tracking with a change in behavior or imply causation.
5. Do not expose identifiers, raw events, URLs, survey text, book content, replays, or credentials. Treat outputs as internal until cumulative disclosure is reviewed.


## Visualization workflow

Use the [synthetic SVG comparison gallery](examples/visualization-mockups/README.md) and its Figma board to choose how to communicate a metric. Keep the observed-user and reconciled-roster denominators separate. Do not put real exports into either design example. Label charts with the question, cohort, UTC window, denominator, and suppression/incomplete status; use Okabe–Ito and do not rely on color alone. The [CLI example report](examples/demo-report/report.md) is a separate synthetic output, not the source of the mockup data.

## Textbook navigation and dwell

For page-to-page movement or duration, follow the [textbook engagement guide](docs/textbook-engagement.md). First audit historical project/cohort coverage and page order. Keep SDK durations and next-page estimates separate; untimed final visits stay unknown. For future capture, add stable book/page IDs without duplicating page views. Run the aggregate-only `scripts/textbook_engagement.py` on a synthetic fixture or approved aggregate export.
