# GitLab support for the flaky-kb scanner and board

**Built on 2026-12-23** (method commits `7e63d75c` and `cad1a4d3`). `flaky-scan/README.md` "GitLab" describes the result and wins over this plan. What changed on the way:
- The setting is `scan.json` `gitlab`, not `source`: GitHub analyses already hold a text under `source`.
- A pipeline's `updated_at` is kept in `runs.jsonl`, not in `allruns.jsonl`: it says when the row was read.
- `resolve` does nothing on GitLab, with or without `--jobs`.
- `parser.report_max_failures` was added: three broken merge requests filled most of `failures.jsonl`.

## Context
Drupal core's code and CI are on its own GitLab (`git.drupalcode.org`). `flaky_scan.py` and the board read GitHub only, so the Drupal analysis cannot scan. Approved by the user on 2026-12-23. The code goes in the method repository (`clfer/flaky-kb`); when: `KNOWLEDGE.md` "Next steps". GitHub analyses must give exactly the same results as before.

Revised after an independent review (Opus, high effort): its 12 findings are folded in. The figures that change the design were recounted on the 7-day sample.

Measured facts: `README.md`, "Where things are" and "What can be read". User decisions on the scan: `KNOWLEDGE.md` "Settings".

## Design

### 1. Source setting
`scan.json`: `"source": {"type": "gitlab", "host": "git.drupalcode.org", "forks": true}`; `repo` stays `project/drupal`. No `source` means GitHub, unchanged. `events` holds GitLab sources (`merge_request_event`, `push`, `schedule`).

Settings the Drupal `scan.json` needs:
| Setting | Why |
|---|---|
| `test_jobs` (new): pattern of test job names, applied before any download | 41 failed PHPStan jobs of the sample publish a JUnit file and would enter the backlog as tests |
| `skip_jobs` (new): "Repeat Class Test" | runs one class 100 times, by hand |
| `parser.maintained_branches_regex`, with `11.5.x` and `12.0.x` | the default matches `11.x` only: "Bear" would stay `unknown` |
| `parser.series_any_job: true` | a test moves between shards ("Kernel 1/3") |
| `broken_run_max_entries: 30` | broken changes |
| `parser.sig_rules` (new): random table names (`test95509186node_access`) | a Drupal rule, so not in the method's code |
| `known_breakages`, `tracker` (new) | sections 5 and 6 |

### 2. New file `flaky-scan/gitlab_source.py` (network only, standard library)
- `graphql()` and `get()`: one shared pace, waits on 429 and 5xx (raises the existing `GhRetryable`), stops the scan on 401/403.
- Listing, by `updatedAfter`, filtered on `createdAt`:
  - core pipelines by source and status, children included;
  - merge requests with pipelines of every project, and their children.
  - Union by pipeline id; follow every `hasNextPage`.
- A pipeline with a failed job marked `retried` gets one read of its jobs, to confirm the last attempt is `success` and not canceled: about 41 pipelines a week on core.
- The listing is made once per process and reused: `scan` needs it three or four times.
- JUnit download by the job's `downloadPath`.

`flaky_scan.py` branches to it in `cmd_collect`, `collect_all_runs`, `collect_reruns`, `failed_runs`, `missing_failed_runs`, `api_failed_runs`, `failed_runs_by_day`, `extra_workflow_reruns` and `cmd_scan`. The last ones loop on `workflows` and fall back to Symfony's names: on GitLab they list once, for all workflows. `scan-report` gets one more expected reason, "no failed test job" (51 of the sample's 211 failed pipelines).

Kept as they are today: a run that failed for a passing reason is not saved and is tried again; errors are written as `error job <id>: ... HTTP nnn`, which `fetch_errors` counts. The new file is added to `METHOD-PATHS`.

**Late retries.** Two of the sample's 44 passes on retry came 42 h and 76 h after the failure. `allruns.jsonl` keeps the pipeline's `updated_at`; within the overlap window, a pipeline whose date changed is read again even if `runs.jsonl` holds it. Its JUnit files are not downloaded twice.

### 3. What a run is
| Field | GitLab value |
|---|---|
| `run_id` | pipeline id, parent and child each a run (ids are unique on the host) |
| `workflow` | child: its `sourceJob.name`; otherwise `main` |
| `event` | the source; a child takes its parent's |
| `branch`, `base` | merge request, and its children: `!<number>` and its target branch (a fork's ref can be `11.x`); otherwise the ref |
| `conclusion` | `failure` or `success`, never GitLab's `failed` |
| `project` | only when it is not `repo` (a fork), so links work |
| `parent` | parent pipeline id, children only |
| `passed_on_retry_job_ids` | failed attempts whose last attempt passed |

`save_run`, `cmd_parse`, `write_ledger`, `RUN_FIELDS`, `with_listing` and the occurrence list of `cmd_classify` each copy a fixed set of fields: all of them carry the new ones. `job_url`, `run_url` and the Candidates rows take host and project from there. GitHub rows gain no field.

### 4. JUnit parser, in `flaky_scan.py`
- The file is stored through `save_job` with `"format": "junit"` in the job's meta, so the parse cache, `--strict` and `rebuild-check` work as they are.
- `parse_junit`: one record per `failure` or `error`; key `Class::method` (data set as in `phpunit`), excerpt = first line that is not the test's own name. Several XML documents in one file are read one by one.
- No file, or no failed test named: `UNATTRIBUTED`. `resolve` does nothing on GitLab unless given `--jobs`, at most 5, read with the user's token (single reads only).

### 5. Classification
All of this applies to GitLab sources only.
- **Passed on retry** is decided per job, by one helper on `passed_on_retry_job_ids`. It replaces the run's conclusion in `RunContext`, `candidate_items` and `pipe_counts`. 37 of the sample's 44 passes are in pipelines that ended failed, and a green pipeline can hold an allowed failure that never passed.
- **"Fails in 3 jobs of the same commit"**: two attempts of one job count once, and the rule does not apply when the same job passed in another pipeline of that commit. Variants and nightly runs share a commit.
- **Known breakage**: `{job, branch, label}`, `branch` compared with the target branch, or with the run's branch when there is none (the 96 Nightwatch jobs are all in child pipelines without a merge request). Conditions: no test named, no attempt passed. Applied in `cmd_classify`, never written in `failures.jsonl`, so removing the rule removes its effect.
- **`branch_version`** reads `11.5.x`, so that a fix missing from a branch is reported.
- Jobs with `allowFailure` are left out.

### 6. Links, site and board
- `link`: `scan.json` `tracker` (address of the tag list, 10 s between pages, cached). Matches class and method names in titles.
- `backfill`: finds issue numbers as it is (`#3613225` is in the commit title). The number is an issue, not a pull request, so its link uses the tracker's issue address (`candidates.js:133`).
- `pull-requests.json`, `board/pages/candidates.js`, `board/index.html`: accept a full merge request URL beside `owner/repo#123`; repository and branch links from the record's host; issue fork as `fork_repo`.
- Board title: a store document, as the site link already is (`data/flaky/links`).
- `board/pr_status.py`: GitLab merge requests by GraphQL without a token (state, draft, head, pipeline status, comment count). Comment text needs a token: `new` is `unknown`, with `activity_since`.
- Docs: `flaky-scan/README.md`, `board/README.md`, the board-refresh skill; `PROTOCOL.md` section 0 (forks) and section 1 steps 2 and 7 point to `KNOWLEDGE.md` keys instead of assuming GitHub.

Method files name no target: Drupal's host, tag and rules live in this repository's `scan.json`; the fixtures use invented names.

## Order of work (in a clone of `flaky-kb`)
1. Reference: in a clean clone of `flaky-kb-clfer`, run `parse --full`, `all` and `pages` with the current scanner and keep the results.
2. Source setting, run fields and links (sections 1 and 3), no GitLab code. Compare with the reference.
3. `gitlab_source.py`, `collect`, JUnit parser.
4. Classification. Then `link`, `scan`, `scan-report`.
5. **A session of its own:** site, board, `pr_status.py`, docs. Then push the method, `git merge method/main` here, create the private board.

Each part is one `[M]` commit that passes `selftest`. The reference comparison is run again after parts 4 and 5.

## Verification
- `python3 flaky-scan/flaky_scan.py selftest`, with new cases: JUnit (failure, error, data set, several documents, no failed test), known breakage, per-job retry, green pipeline with an allowed failure, retry after a first scan, lint job with a JUnit file, known breakage added then removed, `11.5.x` branches, fork links, pagination and refusal with a fake server.
- **No change for GitHub**, both versions on the same inputs, every `flaky-kb-clfer` directory: all of `out/` except `STAMP`, `failures.jsonl`, `runs.jsonl`, and the `pages` data except the build time and commit. `backlog.json` alone would miss a broken link; `classify` alone would miss a changed signature. `parse --full` covers the logs still in a local cache; the rest is covered by the selftest cases.
- **Against the 7-day sample**, on its own pipeline ids (2026-12-16 to 22, core only): 463 failed test jobs once allowed failures are out (577 with them); at least 41 pipelines with a pass on retry, and more on a real scan, since the sample did not read green child pipelines; "Bear" classed `flaky`; the Nightwatch jobs of `11.x` and `11.5.x` as the known breakage, not the one of `10.6.x`.
- **Listing complete:** core merge request pipelines found through merge requests against the direct listing (about 1,058 failed and 1,134 green over 90 days). Any missing pipeline is explained.
- One day with forks on, then `rebuild-check`, `pages` and a look at the site locally.

## Limits
- A pipeline rerun by hand may not update its merge request, so a fork pipeline could be missed; the core comparison measures it.
- 90 days: about 150 listing requests, one more for each pipeline with a retry (about 600 on core, forks not measured), and, estimated from the sample, about 10,000 JUnit files, 1 h 30 at 2 requests a second. It resumes if stopped.
- Files expire after 6 months; failures without a JUnit file (26 of 577) stay unattributed.
