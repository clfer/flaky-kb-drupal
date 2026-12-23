# Exploration scripts (2026-12-22 to 2026-12-23)

They produced the "Sample of 7 days" of `../README.md`. Throwaway code, to be replaced by the GitLab support of `flaky_scan.py`; kept because they show which requests work without a token.

| Script | Does | Run |
|---|---|---|
| `sample.py` | Lists a week's pipelines and jobs (retries included), then reads the JUnit file of each failed test job. No token, 2.5 requests a second at most: 862 requests, about 6 minutes. The dates are set at the top | `python3 -I sample.py <existing dir>` |
| `group.py` | Groups the failures by test and error, with refs, commits and passes on retry | `python3 -I group.py <dir>` |
| `retries.py` | Counts the jobs that failed, then passed in the same pipeline | `python3 -I retries.py <dir>/jobs.json` |

The data is not committed. A copy is on the user's laptop, next to this checkout: `flaky-kb-drupal-sample-2026-12-23/` (`jobs.json.gz`, `failures.jsonl.gz`, the logs read). GitLab keeps the source files 6 months.
