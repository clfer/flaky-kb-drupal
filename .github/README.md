# flaky-kb-drupal

Flaky tests of [Drupal](https://www.drupal.org/): which ones fail at random, why, and how to fix them upstream. Drupal core
comes first, contributed modules later.

This is an *analysis* repository. How flaky tests are found, fixed and reviewed is described in the method it uses,
[flaky-kb](https://github.com/clfer/flaky-kb). The work is done by [Claude Code](https://claude.com/claude-code) sessions,
directed by a person. It is not an official Drupal project.

## Where Drupal's tests run
Drupal core's code, merge requests and CI are on its own GitLab,
[git.drupalcode.org](https://git.drupalcode.org/project/drupal); its issues are on drupal.org. The scanner reads the public
CI results without a token.

## Where to look
| Path | What |
|---|---|
| [KNOWLEDGE.md](../KNOWLEDGE.md) | Settings of this analysis, where everything is, current state and [next steps](../KNOWLEDGE.md#next-steps) |
| [targets/drupal/README.md](../targets/drupal/README.md) | How core's CI works, what can be read from it, how to run its tests |
| [targets/drupal/PATTERNS.md](../targets/drupal/PATTERNS.md) | Known causes of random failures in core |
| [targets/drupal/CHECKLIST.md](../targets/drupal/CHECKLIST.md) | Core's contribution rules, as they apply to these fixes |
| [repro/](../repro) | Investigation notes, one directory per flaky test |
| [flaky-scan/](../flaky-scan) | The scanner |

## Method files
The files listed in [METHOD-PATHS](../METHOD-PATHS) come from [flaky-kb](https://github.com/clfer/flaky-kb) and are edited
there only. Everything else belongs to this analysis.

The same method is used for projects hosted on GitHub in [flaky-kb-clfer](https://github.com/clfer/flaky-kb-clfer).
