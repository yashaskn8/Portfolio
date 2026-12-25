# Hour 9 — recruiter discovery and professional evidence

Six worker workstreams completed independently; the build and QA teams checked the baseline 14-topic index. Four useful policy/evidence destinations were not searchable. The baseline 24 static tests passed; no unavailable webpages or false claims inferred from this gap.

- H09-01: Add four curated topics (claims and evidence boundaries, public architecture source map, privacy, accessibility) and exercise exact search-result navigation, initial count, clearing and no-JS fallback. Existing search semantics unchanged.
- H09-02: Move concise evidence review ahead of detail in professional profile. Explicit LinkedIn connection and GitHub inspection links.
- H09-03: Clarify first-screen summaries and direct public educational example; preserve source restrictions, reported rankings, controlled-check scope and independent reproduction limits.
- Initial candidate static test caught changed prior top-1 label; retained established wording and reran. No weakened test expectation. No claims of hiring success or individual authorship.

Release remains NO-GO pending public hosting verification. No new credential claims, flagship writes, runtime dependency additions or private data published.

Hosted first candidate 46079ca, run 51702996640: browser interaction/layout/axe artifact had zero errors, but WebKit keyboard traversal reported one immediately offscreen focused anchor (Evidence route, stop 40), with visible outline and all controls/footer reached. This failed the accessibility gate; Lighthouse was skipped. No claim of full pass. The equivalent Chromium stop is the fourth note link; WebKit exact target was not recorded in the first receipt. The follow-up makes wrapped search-result links single block focus/touch boxes and preserves the visibility requirement after a bounded 500 ms native-scroll settling check, logs any settling (and href/geometry), and never scrolls the element itself or accepts a different control. Persistent invisibility still fails. The first failed artifact is retained privately.
