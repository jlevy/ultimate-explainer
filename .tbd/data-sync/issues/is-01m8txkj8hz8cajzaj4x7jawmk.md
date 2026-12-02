---
type: is
id: is-01m8txkj8hz8cajzaj4x7jawmk
title: Deep-link check waits 200 ms, so smooth scrolling fails every long view and blocks every real --browser promotion
kind: bug
status: closed
priority: 1
version: 3
labels: []
dependencies: []
parent_id: is-01m8t82s6ae31303jnrxfazfb7
review: null
created_at: 2026-12-02T08:23:14.961Z
updated_at: 2026-12-02T18:26:23.659Z
closed_at: 2026-12-02T18:26:23.659Z
close_reason: "Fixed across layers 2 and 3, merged to main via #2 (6f4ff45) and #4 (9034fe5). Seeded tests failed before each fix; confirmed by the round-4 security review (YES-WITH-FOLLOWUPS) and by coordinator probes."
resolution: null
duplicate_of: null
---
REGRESSION introduced by our own E12 fix (39696b8, check_browser in check.py). Found by the live pilot (G-P7-1) on a real edition. The no-script deep-link check navigates to each view's last heading and waits a fixed 200 ms, but KPress scrolls smoothly inside .kpress-viewport via CSS, which works with scripts disabled. On any long view the target is still moving, so the check fails with 'target is out of view (top at 34235px)'. All three pilot builds were refused for this reason alone. The demo fixture is short, so the test suite passes. Probe (/home/user/ue-pilot/tools/p7_deeplink_probe.py): every target lands at once with reduced motion, and after ~3 s without it. Fix: a browser context with reduced_motion='reduce', plus wait-until-stable polling with a bounded timeout, keeping the check's assertions. Seed a test with a genuinely long view. Assigned to the security-fix writer (same file, layer 3). Blocks #4.

## Notes

Fixed in 74033ab (layer 3): reduced_motion='reduce' plus settle polling (100 ms, bounded at 10 s). Reduced motion alone left 3 errors on the pilot edition, because Playwright routing disables the cache, so web fonts arrive after the first fragment scroll and push the target down. The fix therefore retries ONCE on the settled page via a same-document navigation; a hidden or covered target still fails (guard test test_browser_catches_a_covered_deep_link_target). TRADE-OFF accepted provisionally: a failure on a cold first load alone is no longer reported. The follow-up security review was asked whether the retry can mask a broken anchor. Pilot edition: 13 deep-link errors to 0, twice.
