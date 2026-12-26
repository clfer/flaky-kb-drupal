# Flaky-test knowledge base: Drupal

What this analysis knows about the flaky tests of Drupal: core first (`project/drupal`), contributed modules later (user decision, 2026-12-22). What belongs to one target is in `targets/<stack>/`; this file holds the settings and where things are.

This repository (`clfer/flaky-kb-drupal`, branch `main`) is public. It holds this analysis and the method, taken from `clfer/flaky-kb` with `git merge` (key **Method**) and never edited here. Its sibling `clfer/flaky-kb-clfer` holds the analysis of repositories hosted on GitHub.

**State (2026-12-23): first scan of 90 days done** (`flaky-scan/drupal/SCAN-2026-12-23.md`), one fix reviewed (`dr-01`). Drupal's code, CI and merge requests are on its own GitLab, `git.drupalcode.org`; how the scanner reads it: `flaky-scan/README.md`, "GitLab". Findings of the exploration: `targets/drupal/README.md`. What to do next: "Next steps" below.

**To start a session:** read `PROTOCOL.md`, `LOCAL.md`, this file, then `targets/drupal/`. Where `targets/drupal/CHECKLIST.md` and the method differ, the checklist wins.

## Where things are
The method files name these by key, never by section number or file name.

| Key | What | Where |
|---|---|---|
| **Cloud facts** | What cloud sessions can reach | none: local sessions only so far |
| **Windows repro** | Reproducing CI-only flakes | not applicable: core's CI is Linux only; its "Repeat Class Test" job: `targets/drupal/README.md` |
| **Conventions** | How the target marks flaky tests, its branch rules | `targets/<stack>/README.md`, "Random failures in core"; branches: `CHECKLIST.md` |
| **Test runs** | Test commands, exclusions, known local failures | `targets/<stack>/README.md`, "Local test runs" |
| **PR text** | Merge request text rules | `targets/<stack>/CHECKLIST.md` |
| **Patterns** | Signature → cause → fix rows | `targets/<stack>/PATTERNS.md` |
| **Lessons** | What investigations taught | `targets/<stack>/README.md` |
| **Fix log** | One line per finished fix | `targets/<stack>/FIXES.md` |
| **Checklist** | The upstream's contribution rules | `targets/<stack>/CHECKLIST.md`; the steps from a local commit to a merged change: `targets/<stack>/CONTRIBUTING.md` |
| **Environment file** | A cloud environment | none |

A file exists only when it has content.

## This analysis
What `PROTOCOL.md` leaves to the analysis repository.

### Stacks
| `<stack>` | Upstream | Base | Fork | Board ids | Scan directories (`flaky-scan/`) |
|---|---|---|---|---|---|
| `drupal` | `project/drupal` on `git.drupalcode.org` (project id 59858) | `main` | one shared fork per issue, `issue/drupal-<issue number>` | `dr-NN` | `drupal/` (core and its issue forks) |

### Settings
- **Board:** "Drupal flaky-test fixes", private. Records carry `host: git.drupalcode.org`. Never write Drupal records to the board of another analysis.
- **Fork account and defaults:** no personal fork: Drupal gives one fork per issue, shared by its contributors, created from the issue page. The method's `<repo>-fork` rule does not apply. Local clone of core: `../drupal`.
- **Method** (`METHOD-PATHS` header): `https://github.com/clfer/flaky-kb`, remote `method`, push URL `DISABLED`. Take it with `git fetch method && git merge method/main`, then `python3 flaky-scan/flaky_scan.py selftest`, then `git push origin main` at once. This repository started on 2026-12-23 as a clone of the method at `29c9d83c`.
- **Analysis checkout (`<kb>`):** `flaky-kb-drupal`, next to the core clone, so `../flaky-kb-drupal` from there.
- **Environments:** none (local sessions only).
- **Approvals:** none standing. Issues and comments on drupal.org and git.drupalcode.org are posted by the user. A session may open a merge request or start a repeat job, on the user's go each time ("Token use").
- **Token use (user decisions, 2026-12-22 and 2026-12-23):** scans run without a token. The user's token serves single reads only (one job log, one merge request's comments) until the Drupal Association approves bulk reading. Sessions call the API with it for reading (`glab api`, `GET`), whatever the token would allow, with two exceptions: opening a merge request and starting its "Repeat Class Test" job (commands in `targets/drupal/CONTRIBUTING.md`). Each needs the user's go in chat, for that merge request or that job; one go does not cover the next. Every scripted request sends a user-agent that names the tool, and no personal data.
- **What a scan reads (user decisions, 2026-12-23):** core and the issue forks. JUnit files are read although GitLab's `robots.txt` lists their path: 2 requests a second at most, each file once, stop on a refusal (401, 403).
- **Commit identity:** two values.
  - This repository: `Clément FERRIER <6459155+clfer@users.noreply.github.com>`, unsigned.
  - Drupal fix branches (`PROTOCOL.md` section 1 step 6a): email `57364-cferrier@users.noreply.drupalcode.org`, name as set in the core clone's local config, unsigned.
- **Commit trailer:** Drupal fix branches: none, core forbids AI credit trailers (`targets/drupal/CHECKLIST.md`). Never `Claude-Session:`, here or there.
- **Force-push:** never on this `main`. Issue forks are shared: no force-push without the user's yes.
- **Test runner:** DDEV in the core clone, never the host PHP: `targets/drupal/README.md`, "Local test runs".
- **Review worktree:** `../drupal-review-<slug>`, next to the core clone, with a DDEV project of its own named `drupal-review` (tried on 2026-12-23). `.ddev` is git-ignored, so a new worktree has none:
  - Set up: `mkdir <worktree>/.ddev`, copy `config.yaml`, `config.selenium-standalone-chrome.yaml` and `docker-compose.selenium-chrome.yaml` from `../drupal/.ddev/`, set `name: drupal-review` in the copied `config.yaml`, then in the worktree `ddev start -y` and `ddev composer install`. Test commands: `targets/drupal/README.md`, "Local test runs".
  - Clean up, before `git worktree remove`: `ddev delete -Oy drupal-review`. It deletes that project's database only; never run it on `drupal`.
- **Pre-fix gate:** none beyond the failure-count gate. Upstream needs an issue before a merge request.
- **Review pages:** in Drupal's colours: `targets/drupal/README.md`, "Review pages".
- **Handovers:** on the board.
- **Bots to ignore:** to be set.
- **Candidates page** (`board/README.md` section 3): <https://clfer.github.io/flaky-kb-drupal/>, public, rebuilt by `.github/workflows/pages.yml` on each push to `main` that changes the scans or the page.
- **Examples of PROTOCOL.md rules:** none yet.
- **Examples of PATTERNS.md rows:** none yet.

## Next steps
Written on 2026-12-23. One session per step, in this order unless the user says otherwise. Remove a step once it is done.

`dr-01` and `dr-02` get one drupal.org issue each (user decision, 2026-12-23). How to open them: `targets/drupal/CONTRIBUTING.md`.

1. **`dr-02`, the second failure of the media library test** (`EntityReferenceWidgetTest::testWidget`, line 370, "false is true"): the test fix is ready in the local core clone, not pushed; it is reviewed (GREEN, 2026-12-23). The user opens the drupal.org issue and its fork; then the commit title takes the issue number. A draft for the issue and the notes: `repro/media-library-open-button-disabled/README.md`.
2. **`dr-01`, "Bear"** (`EntityReferenceWidgetTest::testWidget`): the test fix is reviewed (GREEN, 2026-12-23) and ready in the local core clone, not pushed. The user opens the drupal.org issue and its fork; then the commit title takes the issue number. `commit-code-check.sh` passes. Notes: `repro/media-library-widget-tab-request/README.md`. The product bug behind it is a second issue, for the user to decide.
3. **The next causes**, one fixer each, in the order of `flaky-scan/drupal/SCAN-2026-12-23.md`, "Causes to fix, best first". The SQLite lock of Nightwatch (`dr-03`) is fixed and reviewed (GREEN, 2026-12-23), and its merge request is open: 18429, for #3649267. Its CI passes, with Nightwatch on SQLite 7 times of 7. Status: the board. Notes: `repro/nightwatch-sqlite-lock/README.md`. The click of `drupalInstallModule` (`dr-04`) is fixed locally and reviewed (GREEN, 2026-12-23). The fix adapts merge request 17644 of #3600807, which no longer applies: the user comments there and asks its author first. Draft and notes: `repro/nightwatch-module-filter-click/README.md`. The Composer downloads of the Build tests (`dr-05`): three of four tests are fixed locally, not pushed, and reviewed (GREEN, 2026-12-23). The user opens the drupal.org issue and its fork, and posts the CI request; then the commit title takes the issue number. Drafts and notes: `repro/build-tests-github/README.md`. `ModuleFilterTest` (`dr-06`), skipped in core since March: fixed locally, not pushed, and reviewed (GREEN, 2026-12-26). The user opens the drupal.org issue and its fork; then the commit title takes the issue number. Draft and notes: `repro/module-filter-test/README.md`.
4. **Contributed modules**, after core.

Waiting on the user, no hurry:
- Report the Nightwatch breakage of the PHP 8.3 jobs (Node 20 with `jsdom` 31, since #3625623), after one more search and in their own words (`targets/drupal/CHECKLIST.md`, "AI").
- The request to the Drupal Association for bulk log reading is **on hold**: nothing found so far needs it. Take it up again only if a scan shows logs are needed in number.
