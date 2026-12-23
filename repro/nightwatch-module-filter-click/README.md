# dr-04: Nightwatch drupalInstallModule

- Board record: `dr-04` · cause: `nightwatch-module-filter-click` · repository: `project/drupal` · base branch: `main`
- Upstream: #3600807 (open, needs work), merge request 17644, last commit 2026-11-11.
- CI failures: `Timed out while waiting for element <form.system-modules [name="modules[…][enable]"]:disabled>`, then every test that needs the module. Examples: jobs 14922327 (merge request 15975 to `main`, 2026-12-22), 14823776 (fork `drupal-3618770`, 2026-12-19).

- In the scan: 236 failed jobs with one of this cause's 15 entries. 172 show the install itself failing; the other 64 only show what follows and are attached by inference.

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

The independent review ran more, the same day:

| Command | Page | Tests | Result |
|---|---|---|---|
| unchanged | injected | displace, focus trap | both fail, 2 runs of 2 |
| `fix.patch` | injected | same | both pass, 3 runs of 3 |
| unchanged and `fix.patch` | unchanged | `expandCollapseTest`, `navigationDisplaceTest` | 0 failures in 4 runs of each file, for both commands |
| `fix.patch` | 3 mutations: nothing installed by the confirmation page, one module of the list dropped, one dropped without confirmation | `drupalInstallModuleTest` | fails, as it must, 3 of 3 |

So with nothing injected: 2 failures in 15 runs before, 0 in 16 after. The injected repro is the proof, not these counts.

## Merge request 17644
It fixes this cause the same way: no filter, open the `<details>`, check the checkbox. It was read before `fix.patch` was written, and most of the patch's new lines are its lines (author: shubhamgoel); the commit message says so. What it lacks:
- it conflicts with `main` since #3413665 (2026-12-01), in the command and in `drupalInstallModuleTest.js`, which both add;
- its command takes one module name, while `main` accepts a list and `drupalInstallModuleTest` uses one.

It also makes the confirmation optional when `force` is set, which this cause does not need.

## Fix and verification
`fix.patch`, local branch `fix-nightwatch-module-filter-click`, commit `ded6c7f3af6`, reviewed GREEN on 2026-12-23 (as `f1cffa59950`; only the commit message changed since): the filter step is replaced by opening the package's `<details>`, and the command waits for the checkbox to be selected before it submits. Nothing else changes.

- No longer checked, indirectly: that the filter opens a closed package. `ModuleFilterTest` is skipped until #3028968.
- The 16 test files that call the command: every install passes. 3 files fail later, in the same way without the fix. Two of them pass with CI's Chrome arguments; `defaultAdminDrupalMessageTest` still fails in `drupalEnableTheme`, not analysed.
- `commit-code-check.sh` passes.

Not done: a run on Drupal's CI.

## Draft comment for #3600807
For the user to rewrite in their own words (`targets/drupal/CHECKLIST.md`, "AI"). No code goes on merge request 17644 without its author's consent.

> I could reproduce this failure locally. The module filter runs 200 ms after the last key and moves the list. When that happens during the click, another module is installed, or none.
>
> The approach of MR !17644 fixes it: both navigation tests I tried fail on main when I force the filter into the click, and pass with the MR.
>
> Since #3413665, the MR conflicts with main, and drupalInstallModule() accepts a list of modules, which the MR does not.
>
> I have the same approach adapted to the list, written with AI help. @shubhamgoel, do you want to update your MR, or may I push this version to it, with credit to you?
>
> Generated with the help of an LLM.

## Links
- Pattern row: `targets/drupal/PATTERNS.md`
