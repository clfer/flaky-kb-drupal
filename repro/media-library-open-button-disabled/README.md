# dr-02: EntityReferenceWidgetTest::testWidget

- Board record: `dr-02` · entry id: `Drupal\Tests\media_library\FunctionalJavascript\EntityReferenceWidgetTest::testWidget#6a3b58e7`, and the same signature through its subclass `WorkspacesMediaLibraryIntegrationTest` · repository: `project/drupal` · base branch: `main`
- CI failures: `Failed asserting that false is true.`, 140 jobs from 2026-09-24 to 12-17: 121 at line 370, 19 at line 367 (older branches). Example: job 14766879, line 370. Another failure of this test than `dr-01`.

## Intent
When an insertion fills the field, the open button must end up disabled, after it has taken the focus back, so that no more media can be added. Read in the test body and in #3089745, which added both the behaviour and these assertions.

## Mechanism
**Likely**: the code shows the race and an injected delay reproduces it, but a CI report holds no timing.

1. The field is full, so the server sends the open button with `data-disabled-focus`, not yet disabled (`MediaLibraryWidget.php`, line 528).
2. `Drupal.behaviors.MediaLibraryWidgetDisableButton` (`media_library.widget.js`) gives it the focus, then sets `disabled` 50 ms later, to give screen readers time. This delay is wanted.
3. Line 369 finds `data-disabled-focus`, which comes with the HTML, and passes. Line 370 reads `disabled` once, and fails if the timer has not fired yet. Line 371 waits for the same state, one line too late.

Line 405 has the same race, but other checks come before it: no CI failure was seen there. The reads at lines 95 and 392 are safe: there the server itself sends the final state.

## Deterministic repro
`inject.patch` stretches the timer from 50 ms to 2 s. From the core clone, on `main` (1e07b880):

    git apply ../flaky-kb-drupal/repro/media-library-open-button-disabled/inject.patch
    ddev exec "vendor/bin/phpunit -c core/phpunit.xml.dist --filter '::testWidget\$' core/modules/media_library/tests/src/FunctionalJavascript/EntityReferenceWidgetTest.php"

One run each, on 2026-12-23:

| Test | Page | Result |
|---|---|---|
| unchanged | unchanged | passes |
| unchanged | timer at 2 s | fails with the CI message, line 370 |
| only line 370 fixed | timer at 2 s | fails with the same message, at the second read (line 405 of `main`) |
| `fix.patch` | timer at 2 s | passes |
| `fix.patch` | button never disabled (mutation) | fails with the same message, at the wait |

## Fix and verification
`fix.patch`, local branch `fix-media-library-open-button-disabled` of the core clone: in both places, the read of `disabled` moves after the wait that was already there. No assertion is removed or weakened. The class (6 tests, 1 skipped by core), the subclass (6 tests, 3 skipped) and `commit-code-check.sh` pass.

Independent review: not done yet. Also not done: repeated runs without the delay, a run on Drupal's CI. The commit title needs the issue number.

Independent of `dr-01`: the two branches merge without conflict.

## Links
- Pattern row: `targets/drupal/PATTERNS.md`
- No drupal.org issue found for this failure (issues tagged "Random test failure", one web search). #3191559 and #3613225 are about "Bear".
