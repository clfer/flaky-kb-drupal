# From a local commit to a merged change in Drupal core

Pages and issues read on 2026-12-23. The rules and most sources are in `CHECKLIST.md`; this file is the order of the steps. "User" means in the browser, signed in. "Session" means on the user's word only.

## Before the first time
| Need | State on 2026-12-23 |
|---|---|
| Git access agreement accepted (drupal.org profile, tab "DrupalCode access", then <https://git.drupalcode.org>) | done: the GitLab account is active |
| SSH key on <https://git.drupalcode.org/-/user_settings/ssh_keys> | done: `ssh -T git@git.drupal.org` answers "Welcome to GitLab". The key expires on 2027-12-23 |
| Verified email on drupal.org, needed to create issues | to check by the user |
| "Confirmed user" role | not required for issues or forks. Without it, forms go through a spam check |

Sources: [Obtaining Git access](https://classic.drupal.org/docs/develop/git/setting-up-git-for-drupal/obtaining-git-access), [Roles](https://classic.drupal.org/drupalorg/docs/user-accounts/user-roles-and-permissions).

## The steps
Core issues are still on drupal.org; code, merge requests and CI are on GitLab. In the commands, replace `1234567` with the issue number and set the branch name.

### 1. Issue (user)
1. Look once more for an open issue: children of [#2829040](https://www.drupal.org/node/2829040), tag "Random test failure", and the name of the test. One exists: work there.
2. A closed (fixed) issue is not reopened: open a new one that links to it ([Status field](https://classic.drupal.org/docs/develop/issues/fields-and-other-parts-of-an-issue/issue-status-field)).
3. Open the form already filled: a session gives the link, for one issue, with its title and component (URL-encoded). It saves nothing until the user does.

```
https://classic.drupal.org/node/add/project-issue/drupal?title=<title>&field_issue_parent_link=https%3A%2F%2Fwww.drupal.org%2Fnode%2F2829040&categories=1&priorities=400&status=1&version=main&component=<component>&tags=Random%20test%20failure
```

The parameters are those of the "Clone issue" link on every issue page: category 1 is Bug report, priority 400 Critical and 200 Normal, status 1 Active. That link has none for the summary or the related issues: fill these by hand. Tried signed in for #3649267: title, category, priority, status, version, component and tag are filled; the parent was empty once saved, so check it. `robots.txt` forbids `/node/add/` to scripts: only the user opens it.

| Field | Value |
|---|---|
| Title | `[random test failure] Class::testMethod`; add "again" when a closed issue has the same title, as #3636959 did |
| Category, version, status | Bug report, `main`, Active |
| Priority | Critical is the written rule for random failures ([Priority field](https://classic.drupal.org/docs/develop/issues/fields-and-other-parts-of-an-issue/issue-priority-field)). In practice both Critical and Normal are used |
| Component | the module or system of the test |
| Tag, parent, related | "Random test failure"; `https://www.drupal.org/node/2829040`; the earlier issues. Parent and related take full addresses: a bare number is refused ("not valid issues") |

4. Summary: "Problem/Motivation" (error, line, two or three links to failed jobs), "Steps to reproduce", "Proposed resolution", "Remaining tasks". In the user's own words, with the AI disclosure (`CHECKLIST.md`, "AI").
5. Add the new issue to the summary of #2829040, as the policy page asks.

### 2. Fork (user)
On the issue page: "Create issue fork" (under the summary, or "Manage forks, branches, merge requests, and access" under "Issue Tools"). Untick the creation of a branch: step 3 pushes ours. Then "Get push access", until the page says "You have push access". Never fork from GitLab.

Once the user gives the issue number, the session writes `issue_url` (`https://www.drupal.org/node/<number>`) and `fork_repo` (`issue/drupal-<number>`) on the board record, and deletes `issue_link` in the same write.

### 3. Commit and push (session, or user)
In a worktree, so that the core clone's checkout does not move. From the core clone:

```bash
ISSUE=1234567; BRANCH=fix-media-library-widget-tab-request
git fetch origin main
git worktree add ../drupal-mr-$ISSUE $BRANCH && cd ../drupal-mr-$ISSUE
git rebase origin/main
git commit --amend -m "fix: #$ISSUE [random test failure] Class::testMethod"
git log -1 --format='%an <%ae>%n%B' && git diff --stat origin/main
git remote add drupal-$ISSUE git@git.drupal.org:issue/drupal-$ISSUE.git
git push drupal-$ISSUE HEAD:refs/heads/$ISSUE-random-test-failure
```

- `--amend -m` replaces the whole message: keep the body of a commit that has one (`git commit --amend`).
- The rebase and the amend come before the first push. After it, only add commits: the fork is shared, and the merge squashes them.
- The issue page shows the same remote and commands under "Show commands".
- Once merged: `git worktree remove ../drupal-mr-$ISSUE && git remote remove drupal-$ISSUE`, from the core clone.

### 4. Merge request (user, or session on the user's go)
1. Issue page, "Manage forks, branches, merge requests, and access", then "Create MR" next to the branch.
2. Check: from `issue/drupal-1234567`, branch `1234567-random-test-failure`, into `project/drupal`, branch `main`.
3. Title: the commit title. Description: keep `Closes #1234567`, add the AI disclosure. Leave the other options as they are.

Accepted examples have little more than `Closes #…` there: the explanation goes in an issue comment (step 6).

### 5. CI (session for reading; repeat job: user, or session on the user's go)
1. The pipeline starts by itself, in the fork's project. If an unrelated test fails, retry its job.
2. **Repeat Class Test**: in the merge request's pipeline, stage "Additional tests". Click the job's name, not its play button, and add the variable `REPEAT_TEST_CLASS` with the full class name, for example `Drupal\Tests\media_library\FunctionalJavascript\EntityReferenceWidgetTest`. `REPEAT_COUNT` is 100 by default; keep it. In #3191559, runs above about 150 crashed the runner.
3. "Test-only changes" is of no use here: it needs a product change next to the test.

### 6. Review (user, then others)
1. Comment on the issue: the cause, the change, the proof (forced failure before and after, link to the Repeat Class Test job), the disclosure. Set the status to **Needs review**.
2. Another person sets **Reviewed & tested by the community**. The author of a fix does not.
3. **Needs work** comes back with a question: answer it, push a commit, set Needs review again. The user must be able to explain every line.
4. A core committer commits to `main`, cherry-picks to the stable branches and sets **Fixed**. The merge request then closes without being merged, at once or only when the issue closes by itself, two weeks later or more: this is normal.
   To tell an accepted merge request, open or closed, from a refused one (`/flaky-kb-board-refresh`, "Closed or accepted"), read `field_issue_status` in `https://www.drupal.org/api-d7/node/<number>.json` (no token, user-agent `flaky-kb-scan`):
   - 2 (Fixed), 7 (Closed (fixed)) or 15 (Patch (to be ported)): accepted, with a commit to find ("The commit of an accepted merge request", below).
   - 3 (duplicate), 5 (won't fix), 6 (works as designed), 17 (outdated) or 18 (cannot reproduce): refused.
   - any other: the issue is still open.
5. **Patch (to be ported)**: a branch needs its own merge request. Same fork, new branch from `origin/11.x` for instance, same steps from 3.
6. On **Fixed**: open "Contribution record" on the issue and say on whose behalf the work was done (own time, employer or customer). The maintainers give the credit. The issue closes by itself after two weeks.

## The commit of an accepted merge request
Each branch has its own commit, and an issue can have several merge requests: check that the commit is this one's change. In the core clone, for `main`, for the merge request's target and for each other maintained branch (`flaky-scan/drupal/scan.json`, `maintained_branches_regex`):

```bash
git fetch origin
TZ=UTC git log origin/<branch> --grep='#<number>' --date=format-local:%Y-%m-%dT%H:%M:%SZ --format='%h %cd %s'
```

Leave out reverts and what they revert, and commits of other issues that only mention the number. Then compare one of the commits with the merge request:

```bash
git fetch origin refs/merge-requests/<N>/head
git show <sha> | git patch-id --stable
git diff origin/<target>...FETCH_HEAD | git patch-id --stable
```

- Same first field: it is this merge request's change. Different: compare the added and removed lines, since the context may have moved; the same lines are the same change.
- GitLab deletes the ref of some closed merge requests: fetch its branch from the issue fork instead (`git fetch https://git.drupalcode.org/issue/drupal-<number>.git <branch>`). Never read the `.diff` pages with a script: `robots.txt` forbids them.
- For `flaky_scan.py close`: `--fixed-by <number>`, one `--fix-commit <branch>=<sha>` per branch that has the change, and `--merged-at` the earliest of their dates. With `main` alone, entries that also failed on other branches are reported as still open there.

## What the command-line tools can do
`glab` (signed in) and `drupalorg` ([drupalorg-cli](https://github.com/mglaman/drupalorg-cli) 0.17.0) are on the laptop. `drupalorg` creates issues and forks for projects whose issues are on GitLab; core's are still on drupal.org, whose issue API was only seen to read.

| Step | For core |
|---|---|
| 1 Issue, 2 fork and push access, 6 comments and status | browser only. Try `drupalorg issue:create` and `issue:fork` again if core moves to GitLab |
| Check of the fork | `drupalorg issue:get-fork 1234567` |
| 3 Push | `git`, over SSH |
| 4 Merge request | `glab mr create`, below |
| 5 CI | read with `drupalorg mr:status` and `mr:logs`; start the repeat job with `glab api`, below |

The token policy allows a single action that the user could do in the browser. A session may run the two commands below, on the user's go each time (`KNOWLEDGE.md` "Token use"). Neither has been tried here.

```bash
glab mr create --repo project/drupal --head issue/drupal-$ISSUE --source-branch $ISSUE-random-test-failure --target-branch main --title "<commit title>" --description-file <file written by the user>
```

```bash
echo '{"job_variables_attributes":[{"key":"REPEAT_TEST_CLASS","value":"Drupal\\Tests\\<module>\\FunctionalJavascript\\<Class>"}]}' | GITLAB_HOST=git.drupalcode.org glab api -X POST "projects/issue%2Fdrupal-$ISSUE/jobs/<job id>/play" -H "Content-Type: application/json" --input -
```

## What accepted fixes looked like
| Issue | Proof given | Time to commit | Of interest |
|---|---|---|---|
| [#3620770](https://www.drupal.org/node/3620770) `EmphasisTest` | 10 failures in about 36 local runs without the fix; a committer ran the 100 repeats | same day | one line changed |
| [#3632578](https://www.drupal.org/node/3632578) `RecipeFinderTest` | local stress: 18 of 20 runs failed before, 20 of 20 passed after | 16 days, 4 after the merge request | committer asked for a better comment |
| [#3634917](https://www.drupal.org/node/3634917) missing cache table | process logs, new test failing without the fix | 4 days | a product bug, fixed in the same issue |
| [#3636959](https://www.drupal.org/node/3636959) `ResponsiveImageFieldUiTest` "again" | link to one failed job, no repeat run | 6 weeks | new issue for a second race in the same test |
| [#3613225](https://www.drupal.org/node/3613225) "Bear" | reasoning and local check, no repeat run | 12 days, 3 after the merge request | committer asked for `assertExpectedAjaxRequest()` |

So no number of runs is required. A clear cause with a forced failure, before and after, is as much as these had or more.

## One issue or several
- One cause, one issue: "Each issue should fix only one problem" ([Issue scope](https://classic.drupal.org/docs/develop/issues/issue-procedures-and-etiquette/core-scope)). Two races in one test had two issues (#3565218, #3636959). Link them as related.
- Two fixes of one class make each other's repeat runs fail. Say so in both issues. If a reviewer prefers one issue, merge them.
- A product bug behind a random failure: describe it in the test's issue. Reviewers may ask to fix it there, as in #3634917. If it gets its own issue, it needs a regression test.
