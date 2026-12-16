# Textbook movement and time on page

Use this guide for an approved textbook cohort report. The CLI accepts aggregate-only JSON, never connects to PostHog, and never needs credentials. Real exports, reports and identifiers stay in authorized storage; the repository examples are fictional.

## Recover historical data first

1. Identify the production PostHog project, agreed cohort filter, textbook scope, date range and latest fully retained date. For an August–December request, use explicit UTC boundaries (for example August 1 inclusive to January 1 exclusive for a **fully covered** five-month period). Set `complete: false` if the requested window is not fully observable; don't report an unfinished December as a full month. If cohort attribution is missing, report the blocker rather than labeling all visitors as students. Exclude agreed staff/test/bot traffic.
2. Inspect event coverage in PostHog with project-authorized access. Check `$pageview`, `$pageleave`, `$current_url`, `$session_id`, `$window_id`, timestamp and `$prev_pageview_duration` / `$prev_pageview_pathname`. Compare coverage across time and spot-check duplicate or missing route events. Don't send raw events to the CLI, Git, chat, or an external model.
3. Build a versioned table of stable textbook page IDs, canonical paths, old route aliases, and numeric reading order. For old events without IDs, resolve only unambiguous, known paths on the approved host; handle query strings and fragments according to the site's routing rules and discard unknown identifiers. If historical editions differ, use the order for the edition recorded or otherwise independently verified. Don't treat unknown routes as known textbook pages.
4. **Movement:** Within an agreed session and window/tab, order page views by timestamp with reliable tie-breaking. Prefer `$window_id` to prevent cross-tab joins. If missing, validate that joins are reliable or mark ambiguous moves unclassified. Keep non-book and unresolved events as boundaries, so A → an unknown/intervening page → B never becomes A → B. For each adjacent pair, classify the same page, next page, skip forward, or back; include unclassified adjacent candidate pairs in the denominator under a documented rule. A lone page view or exit is not another move. Analyze only one edition or partition by edition. [PostHog Paths](https://posthog.com/docs/product-analytics/paths) is useful for exploration; apply the reading-order map for the actual percentages.
5. **Durations:** Prefer an SDK duration attributed to the previous visit via its page path and session/window; `$pageleave` may carry that duration, and doesn't itself prove coverage. Verify attribution against real telemetry, deduplicate repeated duration observations for a visit, and count one duration per visit. If missing, use elapsed time to the next known page in the same session/window with no unresolved boundary as a separately labeled proxy. Don't use proxy for a visit already timed by SDK. A final visit without a valid end stays untimed. Exclude implausible durations (for example above 1,800 seconds), don't turn them into zero, and disclose the cutoff separately from the session timeout. Report medians and timed visit coverage by method; no method establishes active reading. [PostHog duration guide](https://posthog.com/tutorials/time-on-page).
6. Aggregate inside the authorized environment before exporting. The public tool consumes only approved totals and medians. Its minimum-count checks are a backstop, not proof that repeated visits came from enough distinct students. Apply an upstream minimum-distinct-student check (including complements and combined releases), withhold sensitive rows or the window if needed, and review cumulative disclosure before sharing. Don't publish real data into Figma or public examples.

## Add stable textbook IDs to future page views

- Assign IDs in the book's page metadata/content config (or in a route manifest). A page ID should survive a title change, URL rename or reordering; don't derive it from the title, ordinal, or learner. Store `book_id`, `page_id`, canonical path, old aliases, reading order, and optionally `edition_id` in the manifest. Use opaque slugs such as `sample-textbook` and `sample-intro`, not a user's identifier. Ensure paths and IDs are unambiguous within each edition. If page IDs already exist, reuse them. No HTML `id` attribute is required; metadata can travel from the page model into the browser event.
- Choose one capture owner. Use your current SDK's automatic page-view capture only if you can attach the expected per-page values before it emits. Otherwise use manual capture and disable automatic page-view capture for that same tracker, coordinating with whoever owns shared site analytics. Don't add a second tracker. Check how this change affects existing SDK page-leave and previous-duration instrumentation. Configure the project's existing safe session behavior; don't generate a separate universal user identifier.
- Example for a confirmed manual-capture configuration, in the client route/view handler after the page is committed:

  ```js
  // Each committed navigation invokes this once, not on component rerender.
  posthog.capture('$pageview', {
    book_id: page.bookId,
    page_id: page.id,
    page_order: page.order,
    edition_id: page.editionId,
    canonical_path: page.canonicalPath
  })
  ```

- Test on staging: first load, next page, skipped page, Back, same-page reload, link opening a new tab, tab hidden/close. Expect one page view per intended navigation and verify page properties, no duplicate views, proper duration attribution, no student info in event properties, no private data in URL/query capture, and alignment with project consent and approvals. Confirm history shows route changes for single-page navigation. Don't manipulate live-project settings from this tool.
- If Evin needs **visible, non-idle time**, scope that as new instrumentation: start on committed view, pause when hidden or idle, and send bounded accumulated seconds with book/page metadata at most once for a visit (deduplicate approved delivery retries upstream). Measure final-visit delivery and publish coverage. Don't retrospectively claim this was recorded; don't include text, keystrokes, or learner identity in custom payloads.

## Export aggregate JSON and run

Use [the fictional example](../examples/synthetic-textbook-engagement.json). `moves` contains nonnegative counts for `next`, `skip_forward`, `back`, `same_page`, and `unclassified`; `pages` contains one aggregate row per page and method, never one row per visit. Set `dataset` to `posthog` for a real export, and use approved non-person slugs. Each page/method has `visits` (all observed page visits before timing eligibility), `timed_visits`, and `median_seconds` (null if no usable time). Methods: `posthog_duration`, `next_page_proxy` and optional future `active_visible`. Use disjoint SDK-duration and fallback visit sets and the same page denominator for their separate coverage. Never combine methods into a single median.

```sh
python3 scripts/textbook_engagement.py --input examples/synthetic-textbook-engagement.json --output /tmp/textbook-engagement-demo
```

The command writes Markdown and JSON. Incomplete windows show status only. An entire navigation breakdown is withheld if a positive movement cell is too small. A page duration row is withheld if the timed set or a nonzero untimed complement is too small. A negative privacy or coverage result is a limitation, not a count of zero.
