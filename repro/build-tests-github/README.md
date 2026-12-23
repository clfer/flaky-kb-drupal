# dr-05: Build tests: Composer downloads from GitHub fail

- Board record: `dr-05` · cause: `build-tests-github-download` · repository: `project/drupal` · base branch: `main` (1e07b880)
- CI failures: 168 failed Build jobs with a refused or timed-out download, 2026-09-24 to 2026-12-22. Newest jobs: 14917312 (refused), 14917149 (timeout). Messages: `Could not authenticate against github.com`, `curl error 28 while downloading https://api.github.com/…`, and for the theme test `vendor/autoload_runtime.php): Failed to open stream`.

## Intent
| Test | What it must catch |
|---|---|
| `ComponentsTaggedReleaseTest` | a Composer update must write the constraint of the core version into every component (#3272110) |
| `GenerateThemeTest` | the theme generator works on a codebase installed without its dev packages |
| `ComponentsIsolatedBuildTest` | each component's `composer.json` is enough to install it alone (#3272110: "dependency constraints … will always follow the needs of Drupal core") |
| `UnpackRecipeTest::testUnpackWithComposerMergePlugin` | recipes unpack with the real `wikimedia/composer-merge-plugin` (#3525727) |

## Mechanism
- **Confirmed: two tests download by accident since July 2026.** #3612939 and #3612952 made them faster by not copying `vendor/`; Composer then downloads every package. `11.4.x` never got these changes: in its 13 affected jobs, no GitHub download of these two tests failed (one `repo.packagist.org` timeout). On `main`: 104 and 76 of 120 jobs.
- **The CI job starts with an empty Composer cache.** It receives `vendor/` as an artifact, not the archives.
- **What GitHub answers:**

| Answer | Jobs |
|---|---|
| refused (HTTP 401 or 403; Composer prints no code) | 114 |
| connection timed out (curl 28), nearly always `api.github.com` | 86, of which 32 also had a refusal |
| 429, 503 or 504, in reports of a Build job | about 17 |

- **An exhausted hourly quota is not supported.** Composer then prints "GitHub API limit (60 calls/hr) is exhausted" (checked with the stub). No report has that text. Composer 2.11 prints details in the 9 newest refused jobs: the answer had neither `x-ratelimit-remaining: 0` nor a JSON message. Older jobs print no detail, so they prove nothing either way.
- **Unproven:** why GitHub refuses. The 429 answers of `codeload.github.com` show that some throttling exists, and #3631331 speaks of "GitHub rate limits" without showing an answer. A limit on the runners' address is likely, not shown.

## Deterministic repro
Copy the scripts to `.ddev/repro/` of a core worktree. They act inside its web container only: `github.sh` points GitHub's names to a local stub, or to an address that never answers. No request reaches GitHub. It stops the container's nginx, so DDEV then reports it as unhealthy: use `docker exec`, or `ddev restart`. A worktree also needs the clone's `.git` mounted read-only at its host path, for the theme test.

    .ddev/repro/all.sh base refuse        # the four tests, three at a time
    .ddev/repro/warm.sh base              # refused too, but with a filled Composer cache

Runs of 2026-12-23, one each unless said:

| Tests | GitHub | Result |
|---|---|---|
| unchanged, empty cache | refuses | the 4 classes fail with the CI messages (141 packages refused in `ComponentsTaggedReleaseTest`) |
| unchanged, filled cache | refuses | the tagged-release class (4 tests) and 11 of the 12 theme tests pass, 0 requests |
| `fix.patch`, empty cache | refuses | the 3 classes pass (4, 12 and 1 tests), 0 archives; a second run for each |
| `fix.patch`, empty cache | reachable | `ComponentsIsolatedBuildTest` passes, 0 archives |
| merge plugin test | refuses | still fails: its plugin is not in core |

## Fix and verification
`fix.patch`, local branch `fix-build-tests-github` of the core clone. No assertion is removed or weakened.
- `ComponentsTaggedReleaseTest` and `GenerateThemeTest` copy `vendor/` again. `GenerateThemeTest::setUp()` asserts that its `composer install` worked; alone, this would only give a clearer failure.
- `ComponentsIsolatedBuildTest` installs third-party packages from core's `vendor/`, and leaves Packagist for the packages core lacks (user decision, 2026-12-23). It still installs real packages, at the versions core ships. It no longer checks that the *newest* releases install.

- Mutations, all caught: a wrong constraint (`~1.0`) in the generator; a wrong `generator` value in the generated theme; `masterminds/html5` set to `^1.0` in a component. Packagist still offers a 1.x, so the old test would probably miss the last one (not run).
- Cost: about 1.5 s more per theme test than with a filled cache; none measured for the tagged-release class; about 7 s for the isolated test (24 commands of 0.3 s, estimated), against 18 downloads.
- `--no-install` was tried for the release command and fails: the generator needs the installed `drupal/core`.
- `commit-code-check.sh` passes.

Independent review on 2026-12-23: **GREEN** on `4504c63397c`, by a separate session. It reproduced the CI failures on the base, and the three classes passed once fixed. It repeated the three mutations and added one: a dev-only class used in the theme generator fails the theme test, so `--no-dev` still removes the dev packages. `DrScriptTest` passes too.
- Gap that the base already has, not fixed here: `ComponentsTaggedReleaseTest` passes when the generator writes no `drupal/core-*` requirement at all, because it compares only those present (one case run).

Not done: a run on Drupal's CI, repeated runs, the rest of the Build tests. The commit title needs the issue number.

**What it does not solve.** Of the 187 affected jobs, 149 also fail in the merge plugin test. With the three classes fixed, 38 jobs have no other GitHub failure (18 with two).

## Open: the merge plugin test and the CI
- **`testUnpackWithComposerMergePlugin`: no test fix kept.** The real plugin is its purpose, and core does not ship it. A stub would lose the intent; a new dev dependency of core is the maintainers' choice. It also uses its own empty Composer cache, so a cache filled by the CI does not help it unless the test reads that cache.
- **The CI part:** `ci-request.md`.

## Draft for the drupal.org issue
To rewrite in the user's own words (`targets/drupal/CHECKLIST.md`, "AI"). Steps: `targets/drupal/CONTRIBUTING.md`. Component: `composer`, as #3612939. Related: #3612939, #3612952, #3631331.

> `ComponentsIsolatedBuildTest`, `ComponentsTaggedReleaseTest` and `GenerateThemeTest` fail at random when GitHub refuses a Composer download or does not answer. Examples: https://git.drupalcode.org/issue/drupal-3542341/-/jobs/14917312 and https://git.drupalcode.org/issue/drupal-1255092/-/jobs/14917149. I found 187 failed Build jobs between 24 September and 22 December 2026; 107 passed on a retry.
>
> #3612939 and #3612952 stopped copying `vendor`, so two of these tests now download every package. The third always did. I do not know why GitHub refuses.
>
> To reproduce, make github.com unreachable and empty the Composer cache.
>
> Proposed fix: copy `vendor` again in two tests. In the third, install the third-party packages from core's `vendor`. That test then no longer checks that newer releases install. `GenerateThemeTest` also checks its `composer install`. With GitHub blocked, the changed tests pass.
>
> `UnpackRecipeTest::testUnpackWithComposerMergePlugin` fails for the same reason in 149 of these jobs. It needs a plugin that core does not ship, so it is not fixed here.
>
> Generated with the help of an LLM.

Merge request description: `Closes #<issue>`, then the AI disclosure in the user's words.

## Links
- Pattern row: `targets/drupal/PATTERNS.md`
- #3631331 (vendor cache for the lint jobs, same reason), #3395989 (an older failure of the tagged-release test, closed), #3150040 (scaffold tests, packagist.org), #3508109 (package_manager). No open issue found for these tests.
