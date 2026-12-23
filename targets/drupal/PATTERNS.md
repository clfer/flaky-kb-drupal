# Drupal: signature, cause, fix

General patterns: `PATTERNS.md` at the root. Section 1 is read by `flaky_scan.py candidates`.

## 1. Patterns
| Signature | Likely cause | Fix |
|---|---|---|
| `appears in the text of this page, but it should not` after a Views filter or pager in a modal | an earlier modal was closed before its Ajax answer: the leftover entry of `drupalSettings.views.ajaxViews` takes the filter form of the next modal | wait for that request before closing (`assertExpectedAjaxRequest(<count>)`), never on the announcement, which comes at the click: `repro/media-library-widget-tab-request/README.md` |
