# Drupal core: what the exploration found

Read-only exploration of 2026-12-22 and 2026-12-23, without a token unless noted. `API` = `https://git.drupalcode.org/api/v4/projects/59858` (`project/drupal`).

## Where things are
| What | Where |
|---|---|
| Code, merge requests, CI | GitLab, `git.drupalcode.org/project/drupal`, default branch `main` |
| Core issues | drupal.org (`API/issues` returns none) |
| Fix branches | one shared fork per issue, `issue/drupal-<issue>` |
| Merge request CI | in `project/drupal`, on the merged result (`refs/merge-requests/<n>/merge`). Older ones ran in the issue fork's own project (merge request 17049: pipelines 953902 and 953903, project 243324), so 90-day counts on core miss some. When that happens: not settled |
| Child pipelines | source `parent_pipeline`; linked from the parent by `API/pipelines/<id>/bridges` |

## What can be read
| Data | Without a token |
|---|---|
| `API/pipelines`, `/pipelines/<id>/jobs?include_retried=true`, `/bridges`, `/test_report`, merge requests | yes |
| A job's JUnit file, `<web>/-/jobs/<id>/artifacts/download?file_type=junit` | yes, 30 KB for the job tested |
| `API/jobs/<id>/trace` (log), `API/jobs/<id>`, merge request comments, `/version` | no, 401 |

- Limit announced in the headers: 180 requests a minute.
- `test_report` holds every test of the pipeline: about 15 MB for one failure (pipeline 1118745). Use the JUnit files of the failed jobs instead.
- `artifacts:expire_in: 6 mos` in `.gitlab-ci.yml` for the test jobs.

## Volume
Pipelines updated from 2026-09-23 to 2026-12-22 (`x-total` of `API/pipelines?source=…&status=…&updated_after=…`):

| Source | Failed | Success |
|---|---|---|
| Merge request | 1,055 | 1,131 |
| Child pipeline (`parent_pipeline`) | 2,123 | not counted |
| Schedule | 267 | 1,301 |
| Push | 117 | 489 |

## CI
- Suites: Functional JavaScript (3 parallel jobs, Selenium Chrome), Functional (7), Kernel (3), Unit, Build, Nightwatch. All on Linux, run through `core/scripts/run-tests.sh` with 5 to 24 tests at once.
- `retry: 1` on Nightwatch and Build: GitLab reruns them by itself, so a green pipeline can hide a first failure. The first attempt stays listed with `include_retried=true`, with its JUnit file.
- "Repeat Class Test": manual job of a merge request, runs one class 100 times by default (`REPEAT_TEST_CLASS`, `REPEAT_COUNT`). It is the upstream's own way to check a fix.
- PHP 8.6 unit jobs may fail (`allow_failure`): leave them out of a scan.

## Random failures in core
- Issue title `[random test failure] Class::method`, tag "Random test failure", parent #2829040. Rules: `CHECKLIST.md`.
- 28 commits on `main` from 2025-12-01 to 2026-12-23 mention random or intermittent failures (`git log -i -E --grep='random(ly)?( test)? fail|intermittent|flaky'`). Several contributors work on them: look for an open issue first.
- A test too unstable is skipped with `markTestSkipped('Temporarily skipped due to random failures. See <issue>')`, and re-enabled in an issue of its own.
- Usual JavaScript fix: replace `waitForText()` on a text already on the page by `assertExpectedAjaxRequest(<count>)`.
