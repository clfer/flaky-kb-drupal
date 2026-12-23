# dr-04: Nightwatch drupalInstallModule

- Board record: `dr-04` · cause: `nightwatch-module-filter-click` · repository: `project/drupal` · base branch: `main`
- Upstream: #3600807 (open, needs work), merge request 17644, last commit 2026-11-11.
- CI failures: `Timed out while waiting for element <form.system-modules [name="modules[…][enable]"]:disabled>`, then every test that needs the module. Examples: jobs 14922327 (`main`, 2026-12-22), 14823776 (fork `drupal-3618770`, 2026-12-19).

## Intent
The command must install exactly the modules a test asks for, through the form at `/admin/modules`, confirmation page included, and stop the test when one is not installed. Read in the command, in #3413665 and in `drupalInstallModuleTest.js`.

## Mechanism
**Confirmed**: it happened locally with nothing injected, with the same screen as in CI.

1. The command types the module name in the filter. `system.modules.js` filters 200 ms after the last key (`debounce(filterModuleList, 200)`).
2. The checkbox is visible before that, since every package but "Testing" is open: the wait returns at once and the click starts.
3. The filter runs during the click and moves the list. Another module is selected, or none.

Seen in the first local run of `expandCollapseTest.js`: "Module BigPipe bypass JS has been installed" when `big_pipe` was asked for, as in job 14871400.

`navigationMobileFocusTrapTest`: its reports do not show the `before()` hook, so its jobs were attached by inference. The log of job 14823776 shows that hook failing in `drupalInstallModule`, at the confirmation wait. One log read, the other jobs stay inferred.

Waiting for the filter would not be enough: a pause of 200 ms between two keys runs it on a part of the name, and it runs again later. Not tested.

## Deterministic repro
`inject.patch` makes the waiting filter run when the pointer reaches the page, so between the choice of the click's position and the press. If no pointer comes, it runs after 2 s. Local setup: `targets/drupal/README.md`, "Local test runs".

Runs of 2026-12-23, on `main` (1e07b880):

| Command | Page | Tests | Result |
|---|---|---|---|
| unchanged | injected | displace, focus trap | both fail, 1 run each, with the CI messages |
| merge request 17644 | injected | same | both pass, 1 run each |
| `fix.patch` | injected | same, then `expandCollapseTest`, `drupalInstallModuleTest` | all pass, 1 run each |
| unchanged | unchanged | `expandCollapseTest` (4 runs), `navigationDisplaceTest` (3 runs) | 2 failures of this cause in 7 runs, one in each file |
| `fix.patch` | unchanged | `expandCollapseTest` (5 runs), `navigationDisplaceTest` (3 runs) | 0 failures of this cause in 8 runs |
| unchanged and `fix.patch` | unchanged | 10 modules one by one | 0 failures in 10 installs each |
| merge request 17644 | unchanged | `drupalInstallModuleTest` | fails: no support for a list of modules |
| `fix.patch` | form that installs nothing (mutation) | `drupalInstallModuleTest` | fails, as it must |

## Merge request 17644
It fixes this cause the same way: no filter, open the `<details>`, check the checkbox. What it lacks:
- it conflicts with `main` since #3413665 (2026-12-01), in the command and in `drupalInstallModuleTest.js`, which both add;
- its command takes one module name, while `main` accepts a list and `drupalInstallModuleTest` uses one.

It also makes the confirmation optional when `force` is set, which this cause does not need.

## Fix and verification
`fix.patch`, local branch `fix-nightwatch-module-filter-click`: the filter step is replaced by opening the package's `<details>`, and the command waits for the checkbox to be selected before it submits. Nothing else changes.

- No longer checked, indirectly: that the filter opens a closed package. `ModuleFilterTest` is skipped until #3028968.
- The 16 test files that call the command: every install passes. 3 files fail later, in the same way without the fix. Two of them pass with CI's Chrome arguments; `defaultAdminDrupalMessageTest` still fails in `drupalEnableTheme`, not analysed.
- `commit-code-check.sh` passes.

Not done: a run on Drupal's CI.

## Links
- Pattern row: `targets/drupal/PATTERNS.md`
