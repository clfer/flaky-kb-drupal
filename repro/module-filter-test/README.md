# dr-06: ModuleFilterTest::testModuleFilter

- Board record: `dr-06` · entry id: `Drupal\Tests\system\FunctionalJavascript\ModuleFilterTest::testModuleFilter#9f59d95f` · repository: `project/drupal` · base branch: `main`
- CI failures: `Failed asserting that 2 matches expected 1`, line 72 in #3579443 (2026-03-16); job 13305363 of `issue/drupal-3579767` (2026-11-02), whose change is unrelated.
- Skipped since 2026-03-20 (#3580514) on `main`, 12.0.x, 11.5.x, 11.x and 11.4.x, "until #3028968", a rewrite of all list filters that is still open. Not skipped on 11.3.x and 10.6.x.
- No open issue or merge request for this test (tagged issues and merge requests searched twice on 2026-12-26). #3579443, which reported it with `BlockFilterTest`, is closed as a duplicate.

## Intent
The filter of `/admin/modules` must show only the modules that match the text, also by machine name when the description has no final period, and announce how many are left with the right singular or plural. Read in the test, #2715663 and #2978498.

## Mechanism
1. The filter runs 200 ms after the last key (`debounce(filterModuleList, 200)`, `system.modules.js`), the announcement 200 ms after that (`announce.js`).
2. After each search, the test waits for `#module-node` to be hidden. The first search hides it, so from the second one on the wait returns at once (28 to 84 ms after the typing, measured), and its result is not checked.
3. The test then asks the browser about 512 rows one by one. The rows read before the filter runs are those of the previous search: one of them, plus the right one, gives "2 matches expected 1".

A second way to fail, never seen on CI: a pause in the typing runs the filter on a part of the text.

A slow browser hides the failure: at 170 ms a row, only one or two rows are read too early.

## Deterministic repro
- `inject-late.patch`: from the second search on, the filter runs after 3 s instead of 200 ms.
- `inject-pause.patch`: the filter runs on the first two characters, then on the whole text after 8 s.

"Unskipped" is the test of `main` without its two skip lines. Runs of 2026-12-26 on `main` (1dcb7e44552), about 3 minutes each on a quiet machine:

| Test | Page | Result |
|---|---|---|
| unskipped | late | fails 2 of 2, with the CI message at line 72 |
| fixed | late | passes 3 of 3 |
| unskipped | pause | fails, 1 run, at the first announcement |
| fixed | pause | passes, 1 run |
| fixed, but waiting only for a row to change | pause | fails, 1 run: the reason for the stricter waits |
| unskipped | unchanged | passes 5 of 5: the failure was not seen here without injection |
| fixed | unchanged | passes 4 of 4 |

The wait for the announcement was reworded after the first two "late" passes, the first unchanged one and three of the mutations. The committed version has 1 "late", 1 "pause" and 3 unchanged passes, and the plural mutation.

## Fix and verification
`fix.patch`, local branch `fix-module-filter-test`, commit `f2af292a1df`: the skip is removed; each search waits for its own final state, and each announcement is waited for.

- Mutations of the page, all caught: no row hidden, machine names not searched, plural used for one module, wrong count announced.
- Assertions: none removed or weakened. Two searches now also check which module is left.
- `commit-code-check.sh` passes.
- Independent review of 2026-12-26: GREEN. With the filter 3 s late, the unskipped test fails with the CI message and the fixed one passes; the fixed one also passes when the filter runs on a part of the text. The four mutations are caught on the commit. It also ran the 20 FunctionalJavascript test files of `system`: all pass. A delay of 600 ms did not make the unskipped test fail.

Not done: a run on Drupal's CI. #3600655 asks, for a test that is re-enabled, for 500 repeats next to a version that only removes the skip.

## Draft for the drupal.org issue
To rewrite in the user's own words (`targets/drupal/CHECKLIST.md`, "AI"). Steps and fields: `targets/drupal/CONTRIBUTING.md`. Title `[random test failure] ModuleFilterTest::testModuleFilter`, component `system.module`, related issues #3579443, #3580514, #3028968 and #3600655.

> `ModuleFilterTest::testModuleFilter` failed at random with "Failed asserting that 2 matches expected 1", at line 72. It has been skipped since #3580514. #3579443 reported it. A later failure, on a branch without the skip: https://git.drupalcode.org/issue/drupal-3579767/-/jobs/13305363.
>
> The filter of the modules page runs 200 ms after the last key. After each search, the test waits for the Node module to be hidden. The first search already hides it, so the next waits return at once. The test can then count rows of the previous search.
>
> To reproduce, remove the skip and run the filter 3 s after the last key from the second search on. It fails with the same message, 2 runs of 2. It never failed here with the page unchanged.
>
> Proposed fix: wait for each search's result and announcement, and remove the skip. No assertion is removed. With the delay, the changed test passes 3 runs of 3.
>
> Remaining: 500 repeats on CI, next to a version that only removes the skip, as #3600655 asks. #3028968, still open, rewrites this filter.
>
> Generated with the help of an LLM.

## Related
`BlockFilterTest`, skipped by the same commit, reads its rows right after typing in the same way (21 failures in the scan, "actual size 3 matches expected size 2"). Read, not reproduced.

## Links
- Pattern row: `targets/drupal/PATTERNS.md`
