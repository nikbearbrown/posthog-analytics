# PostHog analytics report

**Synthetic teaching example** | As of 2026-12-14 UTC.

## What learners did

PostHog describes activity of observed book users, not course enrollment or proof of learning.

**Executive summary:** Observed active users: 158 people in the latest completed window. Change vs. preceding window: +18.0 people. Activation: 40.5% (64/158 people) in the latest completed window. Change vs. preceding window: +7.6 percentage points. Funnel completion: 57.8% (37/64 people) in the latest completed window. Change vs. preceding window: +5.6 percentage points. Return rate: 34.8% (24/69 people) in the latest completed window. Change vs. preceding window: -1.9 percentage points.

### Observed active users

![Observed active users by UTC window](charts/active-users.svg)

| From UTC | To UTC (exclusive) | Result |
| --- | --- | --- |
| 2026-11-23 | 2026-11-30 | 120 people |
| 2026-11-30 | 2026-12-07 | 140 people |
| 2026-12-07 | 2026-12-14 | 158 people |
| 2026-12-14 | 2026-12-21 | Incomplete |

### Activation

![Activation by UTC window](charts/activated-users.svg)

| From UTC | To UTC (exclusive) | Result |
| --- | --- | --- |
| 2026-11-23 | 2026-11-30 | 31.7% (38/120 people) |
| 2026-11-30 | 2026-12-07 | 32.9% (46/140 people) |
| 2026-12-07 | 2026-12-14 | 40.5% (64/158 people) |

### Funnel completion

![Funnel completion by UTC window](charts/funnel-completion.svg)

| From UTC | To UTC (exclusive) | Result |
| --- | --- | --- |
| 2026-11-23 | 2026-11-30 | 50.0% (19/38 people) |
| 2026-11-30 | 2026-12-07 | 52.2% (24/46 people) |
| 2026-12-07 | 2026-12-14 | 57.8% (37/64 people) |

### Return rate

![Return rate by UTC window](charts/returning-users.svg)

| From UTC | To UTC (exclusive) | Result |
| --- | --- | --- |
| 2026-11-23 | 2026-11-30 | 31.6% (18/57 people) |
| 2026-11-30 | 2026-12-07 | 36.7% (22/60 people) |
| 2026-12-07 | 2026-12-14 | 34.8% (24/69 people) |

## How reliably we measured it

Telemetry coverage and consistency affect interpretation. Supabase totals are separate.

**Executive summary:** Recognized event share: 94.1% (1,035/1,100 events) in the latest completed window. Change vs. preceding window: -0.9 percentage points. Identified user share: 65.2% (103/158 people) in the latest completed window. Change vs. preceding window: -0.5 percentage points.

### Recognized event share

![Recognized event share by UTC window](charts/known-event-share.svg)

| From UTC | To UTC (exclusive) | Result |
| --- | --- | --- |
| 2026-11-23 | 2026-11-30 | 97.5% (780/800 events) |
| 2026-11-30 | 2026-12-07 | 95.0% (855/900 events) |
| 2026-12-07 | 2026-12-14 | 94.1% (1,035/1,100 events) |

### Identified user share

![Identified user share by UTC window](charts/identified-user-share.svg)

| From UTC | To UTC (exclusive) | Result |
| --- | --- | --- |
| 2026-11-23 | 2026-11-30 | 70.0% (84/120 people) |
| 2026-11-30 | 2026-12-07 | 65.7% (92/140 people) |
| 2026-12-07 | 2026-12-14 | 65.2% (103/158 people) |

## Conclusion and ranked recommendations

The figures describe observed behavior and can suggest what to investigate. They do not establish cause and effect.

1. Confirm that event definitions and telemetry coverage are stable. See [How reliably we measured it](#how-reliably-we-measured-it).
2. If the activation or completion evidence warrants it, find a weak funnel step and test one change. See [What learners did](#what-learners-did).
3. Re-run after another comparable completed period. Do not report participation without an authorized eligible cohort denominator.

Cells and rate complements below 10 are withheld, together with outputs in overlapping windows. Review other sources and prior releases for differencing risk before sharing.
