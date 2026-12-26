# Drupal: signature, cause, fix

General patterns: `PATTERNS.md` at the root. Section 1 is read by `flaky_scan.py candidates`.

## 1. Patterns
| Signature | Likely cause | Fix |
|---|---|---|
| `appears in the text of this page, but it should not` after a Views filter or pager in a modal | an earlier modal was closed before its Ajax answer: the leftover entry of `drupalSettings.views.ajaxViews` takes the filter form of the next modal | wait for that request before closing (`assertExpectedAjaxRequest(<count>)`), never on the announcement, which comes at the click: `repro/media-library-widget-tab-request/README.md` |
| Failed asserting that false is true, on hasAttribute() just after an Ajax response | the attribute is set by a JavaScript timer or behavior after the HTML arrives; the read does not wait | put the read after a wait for that state (`assertJsCondition()`): `repro/media-library-open-button-disabled/README.md` |
| `Could not authenticate against github.com`, `curl error 28 while downloading https://api.github.com`, or `vendor/autoload_runtime.php): Failed to open stream` in a Build test | the test copies the codebase without `vendor/`, or installs packages core does not have: Composer downloads them, and GitHub refuses or does not answer | copy `vendor/`, and assert that `composer install` worked: `repro/build-tests-github/README.md` |
| Nightwatch: `Timed out while waiting for element <form.system-modules [name="modules[…][enable]"]:disabled>`, or a test without the module it installed | the module filter runs 200 ms after the typing and moves the list during the click on the checkbox | do not type in the filter: open the `<details>` and check the checkbox, `repro/nightwatch-module-filter-click/README.md` (#3600807) |
| Nightwatch on SQLite: `General error: 5 database is locked` from `test-site.php install`, then `--site-path undefined` | parallel workers open a new SQLite file at once: the switch to WAL mode fails without waiting | open the file one process at a time before the installs: `repro/nightwatch-sqlite-lock/README.md` |
| `Failed asserting that 2 matches expected 1`, or `actual size 3 matches expected size 2`, after typing in a list filter | the filter runs 200 ms after the last key; the test waits for a state that the previous search already gave, or not at all | after each search, wait with `assertJsCondition()` for a state that only this search gives, not a part of its text: `repro/module-filter-test/README.md` |
