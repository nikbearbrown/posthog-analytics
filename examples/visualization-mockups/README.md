# PostHog learner engagement chart alternatives

The SVGs depict synthetic records only. They are editable vector drawings derived from the same chart specification as the native Figma board. They are not logs, real findings, or a live dashboard.

- 5 comparison panels, each showing three alternatives.
- 15 individually reusable variants, each with a plain-language question, measurement definition and decision.
- 1 complete comparison sheet.

Palette: Okabe–Ito blue, bluish green, and vermilion with neutral UI and a sequential blue ramp. Status is labeled directly; withheld values do not mean zero. Reading tasks and suggested first choices are for comparison, not proof of usability.

Figma file: https://www.figma.com/design/BIviBC72NonSwplZHaxIEi?node-id=1-25

## Compare the variants

| Question | Compare all three | Download individual SVGs |
| --- | --- | --- |
| Weekly reach | [Panel](comparison-panels/q01-weekly-reach.svg) | [Weekly trend](individual-variants/q01-weekly-reach-a-weekly-trend.svg), [Zero-based columns](individual-variants/q01-weekly-reach-b-zero-based-columns.svg), [Rate table](individual-variants/q01-weekly-reach-c-rate-table.svg) |
| First use and drop-off | [Panel](comparison-panels/q02-first-use-and-drop-off.svg) | [Two-lane bars](individual-variants/q02-first-use-and-drop-off-a-two-lane-bars.svg), [Step handoff matrix](individual-variants/q02-first-use-and-drop-off-b-step-handoff-matrix.svg), [Conversion dot plot](individual-variants/q02-first-use-and-drop-off-c-conversion-dot-plot.svg) |
| Return and retention | [Panel](comparison-panels/q03-return-and-retention.svg) | [Annotated heatmap](individual-variants/q03-return-and-retention-a-annotated-heatmap.svg), [Cohort trajectories](individual-variants/q03-return-and-retention-b-cohort-trajectories.svg), [Status-first table](individual-variants/q03-return-and-retention-c-status-first-table.svg) |
| Chapter reach and depth | [Panel](comparison-panels/q04-chapter-reach-and-depth.svg) | [Ordered chapter bars](individual-variants/q04-chapter-reach-and-depth-a-ordered-chapter-bars.svg), [Aligned dot plot](individual-variants/q04-chapter-reach-and-depth-b-aligned-dot-plot.svg), [Annotated chapter table](individual-variants/q04-chapter-reach-and-depth-c-annotated-chapter-table.svg) |
| Instrumentation quality | [Panel](comparison-panels/q05-instrumentation-quality.svg) | [Row disposition strip](individual-variants/q05-instrumentation-quality-a-row-disposition-strip.svg), [Sorted exception bars](individual-variants/q05-instrumentation-quality-b-sorted-exception-bars.svg), [Audit ledger](individual-variants/q05-instrumentation-quality-c-audit-ledger.svg) |

[Full SVG comparison sheet](posthog-engagement-all-variants.svg)

These are design mockups, not screenshots or generated CLI reports. Their figures are independent of the [CLI teaching example](../demo-report/report.md). A roster-based view requires an authorized, reconciled denominator; the CLI's observed active-users count alone cannot support it.

For sharing beyond an approved analytics team, use this synthetic board and the SVGs here. Do not transfer actual PostHog data or internal chart exports into Figma.
