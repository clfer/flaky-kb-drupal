# Draft for the infrastructure team and core's CI maintainers

For the user to post in their own words (`targets/drupal/CHECKLIST.md`, "AI"). Nothing was posted. #3631331 is the
closest issue: it cached `vendor/` for the lint jobs, for the same reason.

> #3631331 cached `vendor/` because GitHub refuses Composer downloads. The "PHPUnit Build" job still downloads: its tests run Composer with an empty cache.
>
> From 2026-09-24 to 2026-12-22, 168 failed Build jobs of core and its issue forks show it. In 114, `api.github.com` refused an archive. In 86, a connection timed out after 10 seconds. Some have both.
>
> Could this job start with a filled Composer cache? For example, "Write lint caches" could publish `COMPOSER_CACHE_DIR` next to `vendor.tar.gz`. A Composer proxy near the runners would also do.
>
> Do the runners share one outgoing address? Do your logs show GitHub's full answer (status, `retry-after`, `x-ratelimit-*`)? The test reports do not.
>
> Generated with the help of an LLM.

## Why not a token
- #3631331 reports that a token was tried and that issue forks do not inherit it.
- A token cannot help a connection that never opens (86 of 168 jobs).
- The reports do not show an exhausted hourly quota (README, "Mechanism").
