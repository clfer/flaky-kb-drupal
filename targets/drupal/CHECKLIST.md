# Drupal core contribution checklist (for flaky-test fixes)

Every rule has a source. Pages are on `classic.drupal.org`, read on 2026-12-23 unless noted. **Re-verify before each merge request.** Where this file and `PROTOCOL.md` differ, this file wins. The steps in order: `CONTRIBUTING.md`.

## Before a fix
| Rule | Source |
|---|---|
| Confirm the failure is random: read the output and rerun the job. The exact same result again is "not likely to be a random test failure". | [How to deal with a random test failure](https://classic.drupal.org/about/core/policies/core-change-policies/how-to-deal-with-a-random-test-failure) (updated 2026-07-26) |
| Search the open issues tagged "Random test failure", then the meta issue #2829040. An open issue exists: comment there, don't open another. A closed one: open a new issue that links to it. | same page; [#2829040](https://classic.drupal.org/project/drupal/issues/2829040); [Status field](https://classic.drupal.org/docs/develop/issues/fields-and-other-parts-of-an-issue/issue-status-field) (2025-05-07) |
| No issue: create a child of #2829040, tagged "Random test failure", with a link to the failing results, and add it to #2829040. | same page |
| Title: `[random test failure] Class::testMethod`. | [Special issue titles](https://classic.drupal.org/docs/develop/issues/fields-and-other-parts-of-an-issue/special-issue-titles) (2026-12-03); #3613225, #3620770 |
| Priority: random failures on the main branches are Critical by definition; Normal is also used in practice. | [Priority field](https://classic.drupal.org/docs/develop/issues/fields-and-other-parts-of-an-issue/issue-priority-field) (2026-12-17); #3613225, #3632578 |
| One problem per issue. | [Issue scope](https://classic.drupal.org/docs/develop/issues/issue-procedures-and-etiquette/core-scope) (2025-12-31) |
| Core issues are on drupal.org, not on GitLab. Contributed projects are moving to GitLab issues one by one: search both. | [GitLab issues](https://classic.drupal.org/docs/develop/issues/gitlab-issues-for-drupalorg-projects) (2026-11-20); GitLab returns no issue for core |

## Branches
| Rule | Source |
|---|---|
| Target `main`. A branch is named only for a bug that exists only there, or for a backport. | [Allowed changes](https://classic.drupal.org/about/core/policies/core-change-policies/allowed-changes) (2026-10-05) |
| Committers commit to `main`, then cherry-pick to stable branches; they may choose `main` only. | [Backport policy](https://classic.drupal.org/about/core/policies/core-change-policies/backport-policy) (2026-05-16) |
| Supported on 2026-12-23: 12.0, 11.5, 11.4 (security only, until 2027-04-21). Drupal 10 ended on 2026-12-11. | [Release schedule](https://classic.drupal.org/about/core/policies/core-release-cycles/schedule) (2026-12-11) |

## Fork, commits and merge request
| Rule | Source |
|---|---|
| Create the fork from the issue page ("Create issue fork"), never from GitLab, then "Get push access". One fork per issue, shared. | [Creating issue forks](https://classic.drupal.org/docs/develop/git/using-gitlab-to-contribute-to-drupal/creating-issue-forks) (2026-09-24) |
| Push over SSH: `git@git.drupal.org:issue/drupal-<issue>.git`. | [Git authentication](https://classic.drupal.org/drupalorg/docs/user-accounts/git-authentication-for-drupalorg-projects) (2026-01-15) |
| Commit and merge request title: `fix: #<issue> [random test failure] Class::testMethod`, or `test:` / `task:`. `By:` credit lines are written at merge. `test:` is defined as "correcting existing tests", but 13 of the 16 random failure fixes on `main` since 2026-06 use `fix:`. | [Commit messages](https://classic.drupal.org/node/3586390) (2026-04-24); `git log main` |
| **No AI credit trailer** in commits (`Co-Authored-By:`, `Assisted-by:`, emoji footer). | `core/AGENTS.md` §5, `main`, 2026-12-23 |
| Run `./core/scripts/dev/commit-code-check.sh`, and PHPUnit on the matching `tests/` directory. | `core/AGENTS.md` §3-4 |
| The author does not set "Reviewed & tested by the community". | Status field, above |
| An accepted merge request is closed, never merged, sometimes weeks after the commit: the issue says whether it was accepted. | `CONTRIBUTING.md`, step 6, item 4 |
| Never leave a merge request with failing checks. | [AI policy](https://classic.drupal.org/docs/develop/issues/issue-procedures-and-etiquette/policy-on-the-use-of-ai-when-contributing-to-drupal) (2026-12-15) |

## AI
| Rule | Source |
|---|---|
| Core discourages AI-written text on drupal.org (issues, merge requests, comments, commit messages). The user rewrites any draft in their own words before posting. | `core/AGENTS.md`, "Discouraged uses" |
| Drafts: at most 180 words, sentences of at most 25 words, facts only, no headers, no filler. | `core/AGENTS.md` §2 |
| Text published with AI help ends with exactly `Generated with the help of an LLM.`, with no model or tool name. It replaces the method's PR footer. Not in source files. | `core/AGENTS.md` §1 |
| Disclose any significant AI-written code or text, in a statement written by a person, at the end of the issue summary, comment or merge request description. For a fix whose few lines are all AI-written, disclose. The contributor answers for every line and must be able to explain it. | AI policy |
| No AI-written code on someone else's merge request without their consent. | AI policy |

## Tokens and scripts
| Rule | Source |
|---|---|
| A token may do single actions the user could do in the browser; automation or bots need prior approval. | [PAT policy](https://classic.drupal.org/docs/develop/git/using-gitlab-to-contribute-to-drupal/policy-for-use-of-personal-access-tokens-pats-and-other-automation) (2026-04-06) |
| Read-only tools "do not necessarily require prior approval", but may be blocked or rate limited, and must identify themselves by user-agent. | [Automation policy](https://classic.drupal.org/node/3583320) |

## Settled on 2026-12-23
- **Proof for a fix:** no written number. Of five accepted fixes, one had a run of the "Repeat Class Test" job (100 passes, started by a committer). Details: `CONTRIBUTING.md`, "What accepted fixes looked like".
- **Disclosure wording:** the AI policy leaves it free ("AI-Generated: Yes (…)" is its example, for code and text); `core/AGENTS.md` fixes the sentence for text. #3634917 and #3632578 used that sentence; #3600845 used "AI-assisted, checked locally on all 4 drivers", after a reviewer asked for a disclosure.

## Not settled
- Whether the method's review page may be linked: no rule found for or against. The AI policy allows full AI output as an attachment when it helps, never pasted as is. Default: no link; state the facts in the issue. The user decides.
- Who may start "Repeat Class Test": the three runs seen were a committer's. Push access to the fork should be enough (inferred from GitLab's roles, not tried).
