# dr-03: Nightwatch on SQLite, "database is locked"

- Board record: `dr-03` · cause: `nightwatch-sqlite-wal-lock` (8 entries: `navigationDisplaceTest`, `expandCollapseTest`, `a11yTest`, `ckEditor5EditorHeightTest`) · repository: `project/drupal` · base branch: `main`
- CI failures: `SQLSTATE[HY000]: General error: 5 database is locked`, from `php ./scripts/test-site.php install`, 462 jobs with this message, all SQLite. Example: job 12861723 (2026-10-14).

## Intent
Each Nightwatch test installs its own site through the real installer, on the database under test, with several workers in parallel. An install that really fails must still fail the test. Read in `drupalInstall.js` and `TestSiteInstallCommand.php`.

## Mechanism
**Confirmed** in Drupal, with and without injection.

1. `yarn run test:nightwatch --workers=3`: the first tests call `test-site.php install` at the same time, all on `db.sqlite`, which does not exist yet.
2. Each install opens it with `PRAGMA journal_mode=WAL` (`Connection::open()` of the SQLite driver). On a file that is not in WAL mode yet, SQLite needs the file for itself, and answers "database is locked" at once when another process holds it, whatever the timeout.
3. The installer stops. The test then has no site: "Logging in" and the later steps fail too (`--site-path undefined`).

Once the file is in WAL mode, the switch is a no-op. PHPUnit jobs are safe: `run-tests.sh` opens the tested database once, to print its version, before it starts its processes. Nightwatch has no such step.

### Why so many since October
Share of SQLite pipelines with this failure, per ISO week (only pipelines whose failed job has a report count as failed):

| Weeks | `main` and `12.0.x` | `11.x` and `11.5.x` |
|---|---|---|
| 39 to 41 (to 2026-10-11) | 2 of 59 | 1 of 32 |
| 42 (from 2026-10-12) | 9 of 27 | 0 of 19 |
| 43 to 52 | 157 of 275 | 19 of 240 |

- **Not core's code.** The same commit `02e77a7b` of `12.0.x` passed on 2026-10-09, 10, 12 and 13, and failed on the 11th and the 14th; `4f9558d8` of `main` passed on the 13th and failed on the 14th.
- **Likely the CI image.** On 2026-10-11 the PHP 8.5 image (`drupalci-environments`, `51ab78f1`) got an opcache file cache for the command line; PHP 8.6 too (`105fd392`). `main` and `12.0.x` run on it, the PHP 8.3 jobs of `11.x` do not. In the two logs read, same commit, the first install took 15 s before (job 12837860) and 9 s after (12861723): faster starts bring the three installs closer together.
- **Not proved:** the two jobs ran on different machines, the logs do not name the image's build, and the same setting changes nothing in the local loop below (12 of 14 with and without).

## Deterministic repro
`inject.patch` makes every process that finds a new file go on at the same moment. `race.sh` runs three installs in parallel; copy it into the worktree's `.ddev/`, which the container sees as `/mnt/ddev_config/`.

    git apply <kb>/repro/nightwatch-sqlite-lock/inject.patch
    ddev exec 'FAST=1 bash /mnt/ddev_config/race.sh 10 0 0'

Runs of 2026-12-23 (PHP 8.5.13, SQLite 3.46.1, DDEV), rounds with a locked install:

| Run | Without the fix | With the fix |
|---|---|---|
| `race.sh`, injected | 10 of 10, two installs of three each time | 0 of 10 |
| `race.sh`, no injection | first 8 rounds: 1; then 12 of 14 | 0 of 14 |
| Nightwatch, 3 workers, first 16 to 20 s, injected (steps of 5 s instead of 2) | 3 of 3 | 0 of 3 |
| Nightwatch, 3 workers, no injection | 0 of 5 (one full run, 4 starts) | 0 of 2 full runs |

Without injection, Nightwatch does not fail on the laptop: the browser sessions start too far apart. The injected Nightwatch runs and one of the two full runs used the first draft of the fix, before the `mkdir` below; the rest of the last column was run on the final code.

## Fix and verification
`fix.patch`, local branch `fix-nightwatch-sqlite-lock` of the core clone. `test-site.php install` first opens the SQLite file under a lock (`sites/simpletest/.sqlite.lock`), so one process creates it and the others find it in WAL mode. The installs themselves stay parallel.

**Why not elsewhere**
- The driver (retry the PRAGMA): a product change for every SQLite site, while a real site is installed by one process.
- `.gitlab-ci.yml` (create the file before the workers): smaller, but contributed modules and local runs keep the failure.

**Intent kept:** no assertion touched. With the fix, an unwritable directory and an unknown profile still make the install fail, with the same message as before. A missing database directory still works: a first draft broke it, hence the `mkdir`. MariaDB installs as before.

**Suites:** `TestSiteApplicationTest` on SQLite (7 tests, 2 marked incomplete by core) and `commit-code-check.sh` pass. The full Nightwatch run has 3 failed tests, `a11yTest` and two of `expandCollapseTest`, the same with and without the fix: a local problem, not analysed.

There is no regression test: it would have to win a race.

Independent review on 2026-12-23: **GREEN** on `c461ae622ed`, by a separate session.
- Injected: without the fix, 3 of 3 rounds of `race.sh` lock and 2 of 3 Nightwatch runs fail; with it, no lock in 3 rounds and 3 runs. One of these 3 runs failed in `expandCollapseTest` after a good install, with the click error of `dr-04`.
- Mutations: a broken installer and a broken displace attribute each fail `navigationDisplaceTest`. An unwritable directory and a corrupt database file still fail the install.
- `TestSiteApplicationTest` (SQLite and MariaDB), `InstallTest` and `commit-code-check.sh` pass. The full Nightwatch suite was not run again.
- Older gap, not fixed here: parallel installs can also collide when they create `sites/simpletest` (`TestSiteInstallCommand.php:206`). The CI creates it first.

Issue: [#3649267](https://www.drupal.org/node/3649267), opened by the user on 2026-12-23. Pushed the same day to its fork, branch `3649267-random-test-failure`, commit `ff6df853439`: same change as the reviewed commit, rebased on `main`, with the issue number in the title.

Merge request: [18429](https://git.drupalcode.org/project/drupal/-/merge_requests/18429), opened by the user on 2026-12-23. In a merge request, the default Nightwatch job does not use SQLite: the proof is in the jobs "SQLite: [8.5-ubuntu, sqlite-3]" and "SQLite: [8.6-ubuntu, sqlite-3]", started by hand.

CI on 2026-12-23, commit `ff6df853439`: the merge request pipeline 1121525 and both SQLite pipelines pass. Nightwatch on SQLite passes 6 of 6 on PHP 8.5 (jobs 14961835, 14962304, 14962426, 14962530, 14963233, 14963537) and 1 of 1 on PHP 8.6 (14961854): three workers, 1170 assertions each, no "database is locked" in the logs. Before the fix, 118 of 275 pipelines had no lock either (weeks 43 to 52): at that rate, six passes in a row would be luck about 0.6% of the time. The user commented on the issue and set it to "Needs review" on 2026-12-23.

## Draft for the drupal.org issue
Used for #3649267, reworded by the user (`targets/drupal/CHECKLIST.md`, "AI"). Steps: `targets/drupal/CONTRIBUTING.md`. Title: `[random test failure] Nightwatch tests on SQLite: database is locked`. Component: `sqlite db driver`, as #3055983. Related: #3055983.

> Nightwatch tests on SQLite fail at random with "SQLSTATE[HY000]: General error: 5 database is locked", while `test-site.php install` runs. Examples: https://git.drupalcode.org/project/drupal/-/jobs/12861723 and https://git.drupalcode.org/project/drupal/-/jobs/14848394. I found 462 failed jobs between 1 October and 22 December 2026, most of them since mid-October, on `main` and `12.0.x` above all.
>
> The three Nightwatch workers install their sites at the same time in one SQLite file that does not exist yet. The driver runs `PRAGMA journal_mode=WAL` when it opens the file. On a new file, SQLite refuses at once if another process holds it. PHPUnit jobs are safe, because `run-tests.sh` opens the database once before it starts its processes.
>
> To reproduce, run `test-site.php install` three times in parallel on a new SQLite file: 12 of 14 tries failed.
>
> Proposed fix: `test-site.php install` first opens the SQLite file under a lock, one process at a time. The installs stay parallel and the driver does not change. With the fix, 0 of 14 tries failed.
>
> I do not know for sure why it became frequent in October. The PHP 8.5 CI image got an opcache file cache for the command line on 11 October, which may bring the installs closer together.
>
> Generated with the help of an LLM.

## Links
- Pattern row: `targets/drupal/PATTERNS.md`
- No earlier drupal.org issue found (issues tagged "Random test failure", two web searches, `git log` on the supported branches). #3055983 (2025-11-25) fixed other SQLite locks, in transactions.
