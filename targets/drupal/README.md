# Drupal core: what the exploration found

Read-only exploration of 2026-12-22 and 2026-12-23, without a token unless noted. `API` = `https://git.drupalcode.org/api/v4/projects/59858` (`project/drupal`).

## Where things are
| What | Where |
|---|---|
| Code, merge requests, CI | GitLab, `git.drupalcode.org/project/drupal`, default branch `main` |
| Core issues | drupal.org (`API/issues` returns none) |
| Fix branches | one shared fork per issue, `issue/drupal-<issue>` |
| Merge request CI | depends on who pushes, most likely on their access to core (inferred: each of 140 users is always on one side). With access: in `project/drupal`, on the merged result (`refs/merge-requests/<n>/merge`). Without: in the issue fork's own project, on its branch. In the 400 newest merge requests (2026-12-23): 336 pipelines in core, 593 in forks. A count on core alone misses most of them |
| Child pipelines | source `parent_pipeline`; parent in the GraphQL field `upstream`, variant name in `sourceJob.name` ("[Daily] MySQL 9.3") |

## What can be read
| Data | Without a token |
|---|---|
| `API/pipelines`, `/pipelines/<id>/jobs?include_retried=true`, `/bridges`, `/test_report`, merge requests | yes |
| A job's JUnit file, `<web>/-/jobs/<id>/artifacts/download?file_type=junit` | yes, 30 KB for the job tested |
| `API/jobs/<id>/trace` (log), `API/jobs/<id>`, merge request comments, `/version` | no, 401 |
| GraphQL, `https://git.drupalcode.org/api/graphql`: pipelines and merge requests with their failed jobs, retries, parents, children and forks | yes |
| GraphQL `testSuite` (failed tests of a job) | no, null |
| Issue API, `https://classic.drupal.org/api-d7/node.json?type=project_issue&field_project=3060&taxonomy_vocabulary_9=38290` (tag "Random test failure", about 300 issues, 50 a page) | yes |

- Limit announced in the headers: 180 requests a minute.
- GraphQL sizes: 100 pipelines with their failed jobs in one request (complexity 58 of 200), 50 merge requests with pipelines, failed jobs and children (92 of 200). 2,026 merge requests were updated in 90 days.
- `robots.txt`: `classic.drupal.org` forbids `/project/issues/search` to scripts and asks for 10 s between requests; use the issue API. `git.drupalcode.org` lists `/api/v*` and `/-/jobs`, the path of the JUnit files; the user's decision on them is in `KNOWLEDGE.md` "Settings".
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
- PHP 8.6 unit jobs may fail in some pipelines and block in others: leave a job out by its `allow_failure` flag, never by its name.

## Local test runs
DDEV 1.25.6 in the core clone (`../drupal` from this repository), PHP 8.5, MariaDB 11.8, Selenium add-on. `ddev start` first, `ddev stop` after; one suite at a time for reliable timings. Checked on 2026-12-23:

The site answers on ports 8080 and 8443, since port 80 is taken on the laptop. If Composer times out while installing core's packages, retry with fewer parallel downloads.

| Suite | Command | Result |
|---|---|---|
| Kernel | `ddev exec 'SIMPLETEST_DB=sqlite://localhost//dev/shm/kernel.sqlite vendor/bin/phpunit -c core/phpunit.xml.dist core/modules/media_library/tests/src/Kernel/MediaLibraryStateTest.php'` | 29 passed, 1 min 30 s |
| Functional JavaScript | `ddev exec vendor/bin/phpunit -c core/phpunit.xml.dist core/modules/media_library/tests/src/FunctionalJavascript/EntityReferenceWidgetTest.php` | 5 passed, 1 skipped by core (#3569225), 1 min 44 s |
| Nightwatch (one file or more) | `ddev exec "cd core && export DRUPAL_NIGHTWATCH_SEARCH_DIRECTORY= DRUPAL_TEST_WEBDRIVER_CHROME_ARGS='--disable-dev-shm-usage --disable-gpu --headless --dns-prefetch-disable'; yarn test:nightwatch modules/navigation/tests/src/Nightwatch/Tests/expandCollapseTest.js"`, after `cp core/.env.example core/.env` and `ddev exec 'cd core && yarn install'` | about 35 s a file |

- Nightwatch: these are CI's Chrome arguments. The add-on's own add `--window-size=1920,1080`, and the navigation tests that change the width then fail. `defaultAdminDrupalMessageTest` fails locally in `drupalEnableTheme`, on `main` too.
- `commit-code-check.sh` in a worktree: the container does not see the clone's `.git`, and the script answers "There are no files to check" with exit code 0. Mount it: a `.ddev/docker-compose.gitdir.yaml` with the volume `<clone>/.git:<clone>/.git:ro` for the service `web`, same path on both sides. Read the output, not the exit code.

## Review pages
The review pages (`REVIEW-ARTIFACT.md`) use Drupal's colours: `review-theme.css`, in this directory.
- Paste the whole file as the page's only `<style>`, and load its font: `<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans:wght@400;600;700&display=swap">`. What only one page needs goes after it, in the page.
- The EN/FR and light/dark controls are the block of `REVIEW-ARTIFACT.md`, "Language and theme controls", at the end of `.top`; the theme already sets their colours.
- A page made before the theme: replace its `<style>` and its font link, and add that block in place of its language button, nothing else. The class names are the same.
- Drupal's logo is not used: these pages are not official.

## Random failures in core
- Issue title `[random test failure] Class::method`, tag "Random test failure", parent #2829040. Rules: `CHECKLIST.md`.
- 28 commits on `main` from 2025-12-01 to 2026-12-23 mention random or intermittent failures (`git log -i -E --grep='random(ly)?( test)? fail|intermittent|flaky'`). Several contributors work on them: look for an open issue first.
- A test too unstable is skipped with `markTestSkipped('Temporarily skipped due to random failures. See <issue>')`, and re-enabled in an issue of its own.
- Usual JavaScript fix: replace `waitForText()` on a text already on the page by `assertExpectedAjaxRequest(<count>)`.

## Sample of 7 days
Pipelines updated from 2026-12-16 to 2026-12-22 (UTC): failed ones of every source above and successful merge request ones, 305 in all; successful child pipelines were not read. 862 requests, no token, no refusal.

| Measure | Count |
|---|---|
| Failed test jobs (attempts included) | 577 |
| … with no JUnit file | 26 |
| … whose JUnit file names no failed test | 160: Nightwatch 96, Unit 63 (nearly all PHP 8.6), Functional 1 |
| … with more than 30 failures (broken change, left out below) | 86 |
| Pipelines where a test job failed, then passed on a retry (same commit) | 41, of which 7 jobs in merge request pipelines that ended green |
| Those retried jobs whose failed test is named | 42 of 44 |
| Distinct test + error pairs | 411, of which 45 on two refs or more, or passed on retry |

**Nightwatch jobs that name no test: a broken environment, not a flake.** 96 jobs: `11.5.x` (72), `11.x` (23), `10.6.x` (1). Five logs read with the token on 2026-12-23, one request each (jobs 14909999, 14837773, 14701600, 14816880, 14735587):
- The four of `11.5.x` and `11.x` are the same crash. `drupalHtmlBuilderTest.js` loads `jsdom` 31, which loads `undici` 8.12.4, which stops at `createZstdDecompress.bind`: "Cannot read properties of undefined (reading 'bind')". The PHP 8.3 image has Node 20.20.2; `undici` 8.12.4 needs Node 22.19 or later, `jsdom` 31.0.1 needs 22.22.2 or later. Core's `package.json` still accepts Node 20.
- Started with #3625623 (2026-12-01, `cfa8f441` on `11.5.x`, `7b20c05a` on `11.x`), which moved `jsdom` from 27 to 31.
- A passing job of the same branch (14908777, PHP 8.5 image) has Node 24.24.0 and passes that test.
- Both attempts failed in all 50 pipelines that retried. The other 91 jobs were not read: same cause is inferred.
- Nightwatch prints "PASSED" and writes no failure in its reports, because the file crashes before any test is registered. Only the exit code and the log show it.
- `main` needs PHP 8.5, whose image has a recent Node: not affected.
- No issue found on drupal.org with three searches ("drupalHtmlBuilderTest", "undici", "jsdom Node 20").
- The `10.6.x` job is another failure: "Logging in as an admin user failed" in `a11yTestAdmin`, also absent from the JUnit file. That branch is no longer supported.

For a scan: treat a Nightwatch job on `11.x` or `11.5.x` that fails on every attempt and names no test as this known breakage, until it is fixed upstream.

### Strongest signals
"Refs" counts merge requests and branches. A test failing on several refs can also be broken on a branch: only a pass on retry, or unrelated merge requests, points to flakiness.

| Test | Error | Refs | Failed jobs | Passed on retry | Reading |
|---|---|---|---|---|---|
| `package_manager` Build tests: `PackageInstallTest`, `PackageInstallSubmoduleTest`, `PackageUpdateTest` | `Error response:` | 5 | 51 to 58 each | 23 to 26 | flaky; skipped on `main` by #3586618 (issue #3508109 to re-enable) |
| `EntityReferenceWidgetTest::testWidget` and its subclass `WorkspacesMediaLibraryIntegrationTest::testWidget` | "Bear" still on the page | 9 (6 merge requests, `12.0.x`, `11.5.x`, `11.x`) | 15 | 2 | flaky, still on `main` after its fix, see below |
| `UnpackRecipeTest::testUnpackWithComposerMergePlugin` | exit code | 3 | 3 | 2 | probably flaky |
| `navigationDisplaceTest`, `a11yTest` (Nightwatch, navigation) | several | 2 to 3 | 2 to 6 | 1 to 2 | probably flaky |
| `MultipleRequestsPerformanceTest::testUmamiPerformance` | asset size out of range | 4 | 4 | 0 | probably the changes themselves |
| `UpdateScriptTest`, `UpdateScriptMissingExtensionTest` | missing link | 4 | 4 | 0 | not settled: same jobs, no retry |
| `HtmxDynamicFormTest::testWrapperFormat`, `AdminTableDragTest::testTableDragChangedWarning` | element or text missing | 3 | 3 to 4 | 0 | to watch |

### First candidate: "Bear" in the media library
- Fixed once: #3613225 (`b2307c25`, 2026-08-06) replaced two waits by `assertExpectedAjaxRequest(9)` and `(10)`. It is on `main` and `12.0.x`, not on `11.5.x`.
- Still failing on code that has the fix: merge request pipelines 1118745 and 1118699 (base `2fd326b2` on `main`; neither change touches `media_library` or JavaScript) and `12.0.x` pipelines 1116749 and 1111206. A comment of 2026-09-16 on the issue says it still appears often.
- On `11.5.x` the failures may only be the missing backport: treat them apart.
- Mechanism on `main` and fix: `repro/media-library-widget-tab-request/README.md` (2026-12-23).

### Verdict
Worth a full scan: retries of the same commit name the failed test in almost every case, without a token. The scan must read green merge request pipelines and child pipelines too, and keep retried jobs.
