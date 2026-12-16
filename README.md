# PostHog Analytics

Claude Code/Codex skill and dependency-free Python 3.9+ CLI. It converts authorized PostHog aggregate data into a Markdown report with executive summaries and ranked recommendations, JSON, and SVG charts. It never connects to PostHog.

## Try it locally

    python3 scripts/analyze.py --output demo-report
    python3 -m unittest discover -s tests -v

Open `demo-report/report.md` or browse the [checked-in example report](examples/demo-report/report.md). The bundled input and report are synthetic. With verified access, prepare an approved aggregate export and run:

    python3 scripts/analyze.py --input /authorized/location/aggregates.json --output local-reports/pilot --minimum-cell 10

Set the dataset field to posthog only for a real export. Keep real outputs outside version control. On export, fix the product scope, UTC windows, canonical event definitions, identity counting, and data exclusions. Put the repository in your agent's local skill directory, or use the CLI without an agent.

## Aggregate input contract

Use [this example](examples/synthetic-aggregates.json) as the format. Each series has a metric and nonoverlapping windows with start and end_exclusive in ISO date format. as_of is the exclusive end of the fully available dates in UTC.

| Metric | Values | Unit and design |
| --- | --- | --- |
| active_users | value | Distinct observed users meeting the agreed activity definition |
| activated_users | numerator, denominator | Activated people of eligible observed people |
| funnel_completion | numerator, denominator | Completed people of first-step entrants with a fully observed conversion window |
| returning_users | numerator, denominator | People returning within a fixed fully observed horizon of eligible observed starters |
| events, sessions | value | Count using the same instrumentation and rules throughout |
| known_event_share | numerator, denominator | Recognized events of all in-scope captured events |
| identified_user_share | numerator, denominator | Identified people of distinct observed people |

Do not include raw rows or properties such as emails, IPs, identifiers, session replays, URLs, or free text. Export aggregated insights and normalize the output locally before handing it to this tool. Do not compare PostHog observed users directly with a Supabase enrollment count; cohort participation requires an authorized eligibility denominator. Changes are descriptive, not causal.

Counts, rate numerators, and complements below the threshold are withheld, together with outputs in overlapping windows. Incomplete windows never disclose values. These safeguards are not differential privacy. Before sharing real results, review differencing against earlier releases and external totals.

PostHog references: [Trends](https://posthog.com/docs/product-analytics/trends), [Funnels](https://posthog.com/docs/product-analytics/funnels), [Retention](https://posthog.com/docs/product-analytics/retention).


Charts use the Okabe–Ito palette. A withheld value shows a fixed-size hatch swatch (not a bar of estimated magnitude); each status is also spelled out in text.

For a real-data pilot, use a verified project and an approved product-scoped **aggregate** export. The bundled examples are synthetic.

## Visualization mockups

- [SVG gallery](examples/visualization-mockups/README.md): 15 individual variants, five side-by-side panels, and one full sheet.
- [Figma comparison board](https://www.figma.com/design/BIviBC72NonSwplZHaxIEi?node-id=1-25): view the same designs on five canvases.

For each chart, start with the question, cohort and denominator. Use the Okabe–Ito categorical palette; show incomplete and withheld values with text and distinct shapes or patterns, not as zeros. The mockups use a separate synthetic design dataset. The example report above shows what the CLI produces today.

## Textbook navigation and dwell

Use the [volunteer implementation guide](docs/textbook-engagement.md) to audit historical events and add stable page metadata for future logging. The separate aggregate-only CLI reports reading-order transitions, median durations by method, and timing coverage. It does not access production or require credentials.

    python3 scripts/textbook_engagement.py --input examples/synthetic-textbook-engagement.json --output /tmp/textbook-engagement-demo
