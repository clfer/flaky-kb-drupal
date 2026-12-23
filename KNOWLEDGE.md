# Flaky-test knowledge base: Drupal

What this analysis knows about the flaky tests of Drupal: core first (`project/drupal`), contributed modules later (user decision, 2026-12-22). What belongs to one target is in `targets/<stack>/`; this file holds the settings and where things are.

This repository (`clfer/flaky-kb-drupal`, branch `main`) is public. It holds this analysis and the method, taken from `clfer/flaky-kb` with `git merge` (key **Method**) and never edited here. Its sibling `clfer/flaky-kb-clfer` holds the analysis of repositories hosted on GitHub.

**State (2026-12-23): exploration done, no scan yet.** Drupal's code, CI and merge requests are on its own GitLab, `git.drupalcode.org`; the method's scanner and board assume GitHub and cannot scan it yet. No scan directory, no board. Findings: `targets/drupal/README.md`. What to do next: "Next steps" below.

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
| **Checklist** | The upstream's contribution rules | `targets/<stack>/CHECKLIST.md` |
| **Environment file** | A cloud environment | none |

A file exists only when it has content.

## This analysis
What `PROTOCOL.md` leaves to the analysis repository.

### Stacks
| `<stack>` | Upstream | Base | Fork | Board ids | Scan directories (`flaky-scan/`) |
|---|---|---|---|---|---|
| `drupal` | `project/drupal` on `git.drupalcode.org` (project id 59858) | `main` | one shared fork per issue, `issue/drupal-<issue number>` | `dr-NN` | none yet |

### Settings
- **Board:** not created yet. The method's board page carries the title of another analysis's board and links to GitHub only: never write Drupal records to that board. It comes with the GitLab support of the method.
- **Fork account and defaults:** no personal fork: Drupal gives one fork per issue, shared by its contributors, created from the issue page. The method's `<repo>-fork` rule does not apply. Local clone of core: `../drupal`.
- **Method** (`METHOD-PATHS` header): `https://github.com/clfer/flaky-kb`, remote `method`, push URL `DISABLED`. Take it with `git fetch method && git merge method/main`, then `python3 flaky-scan/flaky_scan.py selftest`, then `git push origin main` at once. This repository started on 2026-12-23 as a clone of the method at `29c9d83c`.
- **Analysis checkout (`<kb>`):** `flaky-kb-drupal`, next to the core clone, so `../flaky-kb-drupal` from there.
- **Environments:** none (local sessions only).
- **Approvals:** none standing. Issues, comments and merge requests on drupal.org and git.drupalcode.org are posted by the user.
- **Token use (user decision, 2026-12-22):** scans run without a token. The user's token serves single reads only (one job log, one merge request's comments) until the Drupal Association approves bulk reading. Sessions call the API with it for reading only (`glab api`, `GET`), whatever the token would allow. Every scripted request sends a user-agent that names the tool, and no personal data.
- **Commit identity:** two values.
  - This repository: `Clément FERRIER <6459155+clfer@users.noreply.github.com>`, unsigned.
  - Drupal fix branches (`PROTOCOL.md` section 1 step 6a): email `57364-cferrier@users.noreply.drupalcode.org`, name as set in the core clone's local config, unsigned.
- **Commit trailer:** Drupal fix branches: none, core forbids AI credit trailers (`targets/drupal/CHECKLIST.md`). Never `Claude-Session:`, here or there.
- **Force-push:** never on this `main`. Issue forks are shared: no force-push without the user's yes.
- **Test runner:** DDEV in the core clone, never the host PHP: `targets/drupal/README.md`, "Local test runs".
- **Review worktree:** to be set with the test runner.
- **Pre-fix gate:** none beyond the failure-count gate. Upstream needs an issue before a merge request.
- **Handovers:** no board yet, so none; state is in this file and `targets/drupal/README.md`.
- **Bots to ignore:** to be set.
- **Candidates page:** none yet.
- **Examples of PROTOCOL.md rules:** none yet.
- **Examples of PATTERNS.md rows:** none yet.

## Next steps
Written on 2026-12-23. One session per step, in this order unless the user says otherwise. Remove a step once it is done.

1. **Plan the scanner's GitLab support** (plan mode, the user approves before any code). The code goes in the method repository, `clfer/flaky-kb`, never here.
   - Input: `targets/drupal/README.md`, and `targets/drupal/exploration/` for the requests that work without a token.
   - Scanner: a source setting in `scan.json`; GitLab counterparts of `gh`, `collect`, `collect_all_runs`, `collect_reruns`, `failed_runs`, `fetch_runs`, `failed_jobs_graphql`, `zip_logs`, `job_url`, `run_url`, `add_bases`, `link`, `backfill`, `fetch_errors` and the pull request links of `pages`; a parser for JUnit files.
   - It must read green merge request pipelines and child pipelines, keep retried jobs, leave out the PHP 8.6 jobs that may fail, and recognise the Nightwatch breakage of Node 20.
   - Settle first: when merge request pipelines run in the issue fork's project instead of core's; how to tie a child pipeline to its parent without one request each.
   - Board and rules: merge request links and states, the board title as a setting, issue forks beside `<repo>-fork`, duplicate search on drupal.org.
   - Check: `selftest`; and in a clean clone of `flaky-kb-clfer`, the same `out/backlog.json` from the old and the new scanner (`rebuild-check` cannot show it, it compares the new code with itself).
2. **Build it**, then take the method here (`git merge method/main`) and create the private Drupal board.
3. **Scan 90 days of core**, triage, and publish the Candidates site.
4. **First fix: "Bear"** (`EntityReferenceWidgetTest::testWidget`). Can start before step 1 if the user prefers: the evidence is in `targets/drupal/README.md`, and the test runs locally. Begin with the request counter: does `assertExpectedAjaxRequest(9)` pass on an earlier request? Look at #3569225 first, and work on a new or reopened issue, never on someone else's merge request.
5. **Contributed modules**, after core.

Waiting on the user, no hurry:
- Report the Nightwatch breakage of the PHP 8.3 jobs (Node 20 with `jsdom` 31, since #3625623), after one more search and in their own words (`targets/drupal/CHECKLIST.md`, "AI").
- The request to the Drupal Association for bulk log reading is **on hold**: nothing found so far needs it. Take it up again only if a scan shows logs are needed in number.
