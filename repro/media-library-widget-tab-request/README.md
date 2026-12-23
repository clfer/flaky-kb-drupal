# dr-01: EntityReferenceWidgetTest::testWidget

- Board record: `dr-01` · entry id: `Drupal\Tests\media_library\FunctionalJavascript\EntityReferenceWidgetTest::testWidget#a3ec60e0`, and the same test through its subclass `WorkspacesMediaLibraryIntegrationTest` · repository: `project/drupal` · base branch: `main`
- CI failures: `The text "Bear" appears in the text of this page, but it should not.` at line 250, 183 jobs at this line on 106 merge requests and branches, 63 of them passed on a retry (2026-09-24 to 12-22; one job of a broken change left out), and 62 more at another line, nearly all on older branches, e.g. pipelines 1118745 (`!17049`), 1118699 (`!17483`), 1116749 (`12.0.x`).

## Intent
The media library's name filter must update the list in the modal: with "Dog" typed, "Bear" leaves the page. Read in the test body and in #3613225, whose request counter is kept.

## Mechanism
**Likely**: shown with an injected delay only; a CI report holds no trace of the request order.

1. The test opens "Type Three" with the space bar (request 5 of the page), waits for the announcement, then closes the modal. The announcement is made at the click, 200 ms later at most (`core/misc/announce.js`), not at the response.
2. On a slow runner the response comes after the modal is closed and before the next one is filled. Its settings register its view in `drupalSettings.views.ajaxViews`, but its content has no place to go, so nothing ever removes that entry (`detach` in `core/modules/views/js/ajax_view.js` looks for the view on the page).
3. In the next modal, `Drupal.behaviors.ViewsAjaxView.attach` goes through all entries in order. The leftover comes first and takes the filter form (`once('exposed-form')`, found by view name), with a selector that names its own view.
4. "Apply filters" sends the right request, counted as number 9 or 10. The answer replaces `.js-view-dom-id-<leftover>`, which is not on the page: "Bear" stays.

State read just before the click, with the delay: two registered views, only the second on the page, the button bound to the first.

**This is also a product bug**: a person who changes tab, closes the modal before the answer and opens it again gets a filter that does nothing. Not fixed here.

## Deterministic repro
`inject.patch` delays request 5 by 340 ms. From the core clone, on `main` (2fd326b2):

    git apply ../flaky-kb-drupal/repro/media-library-widget-tab-request/inject.patch
    ddev exec "vendor/bin/phpunit -c core/phpunit.xml.dist --filter '::testWidget\$' core/modules/media_library/tests/src/FunctionalJavascript/EntityReferenceWidgetTest.php"

- Without the fix: fails with the CI message (1 run of 1). A shorter loop with the same steps failed the same way in 21 runs of 21 with a delay of 280, 340 or 400 ms, and in 0 of 17 with 0 or 200 ms. Near 460 ms the answer lands in the new modal instead: another failure ("Dog" missing).
- With `fix.patch`: passes (1 of 1).
- The delay to use depends on the machine: the answer must come after the modal is closed and before the next one is filled.

## Fix and verification
`fix.patch`, local branch `fix-media-library-widget-tab-request` of the core clone: wait for request 5 before closing the modal, with the test's own counter. No assertion removed or weakened. Checked on 2026-12-23: the whole class (6 tests, 1 skipped by core), the subclass's `testWidget`, phpcs and phpstan.

Independent review on 2026-12-23: **GREEN**. The reviewer reproduced the CI failure with a late response, broke the filter in two ways (server ignoring it, response not applied) and the fixed test failed on "Bear" both times; all of `media_library` and `WorkspacesMediaLibraryIntegrationTest` pass. cspell, run apart with core's settings: no issue. The whole `commit-code-check.sh` passes, cspell included. Not done: repeated runs without the delay, a run on Drupal's CI. The commit title needs the issue number.

On `11.5.x` and `11.x`, #3613225 is missing: its backport comes first.

The same test also fails at line 370, "Failed asserting that false is true" (121 jobs, and 19 at line 367, 18 of them on older branches): the open button is not yet disabled after the insertion. Another cause, not covered by this fix: `dr-02`, `repro/media-library-open-button-disabled/README.md`.

## Links
- Pattern row: `targets/drupal/PATTERNS.md`
- Earlier fix: #3613225, closed. #3569225 is about another test (`testWidgetPreview`).
