---
title: Remotes & Collaboration
order: 4
---

## What is a remote, and what is origin?

A **remote** is a named URL of another copy of the repository, usually on GitHub, GitLab or Bitbucket. **origin** is simply the default name `git clone` gives to the repository you cloned from; nothing else about it is special.

```bash
git remote -v                                   # list remotes with fetch/push URLs
git remote add upstream git@github.com:acme/shop.git
git remote set-url origin git@github.com:me/shop.git   # e.g. switch HTTPS -> SSH
git remote rename origin old-origin
git remote remove old-origin
git remote show origin                          # branches, tracking info, stale refs
```

A fork workflow typically has two remotes: `origin` (your fork) and `upstream` (the original project).

## What are remote-tracking branches like origin/main?

**Remote-tracking branches** (`refs/remotes/origin/*`) are your local, read-only snapshot of where the branches on a remote were the **last time you fetched**. You do not commit to them; `git fetch` updates them.

```bash
git fetch origin
git branch -r                     # list remote-tracking branches
git log main..origin/main         # commits on the remote you do not have yet
git diff main origin/main
git fetch --prune                 # delete origin/* refs whose remote branch was deleted
git config --global fetch.prune true
```

`origin/main` can be stale: it only changes when you fetch, pull or push.

## What is the difference between git fetch and git pull?

| | `git fetch` | `git pull` |
|---|---|---|
| Downloads new commits | Yes | Yes |
| Updates remote-tracking branches (`origin/*`) | Yes | Yes |
| Changes your current branch / working tree | **No** | **Yes** |
| Equivalent to | | `git fetch` + `git merge` (or `git rebase`) |

```bash
git fetch origin                 # safe: look before you integrate
git log --oneline main..origin/main
git merge origin/main            # or: git rebase origin/main

git pull                         # fetch + integrate the upstream into the current branch
```

`fetch` is always safe; `pull` can produce merge commits or conflicts. Since Git 2.33.1, if your branch and its upstream have **diverged** and you have not configured a strategy, `git pull` stops with "Need to specify how to reconcile divergent branches". Choose one:

```bash
git config --global pull.rebase true    # rebase local commits on top
git config --global pull.rebase false   # merge (classic behaviour)
git config --global pull.ff only        # only fast-forward, otherwise fail
```

## What does git pull --rebase do, and why prefer it?

Instead of merging the upstream into your branch, it fetches and then **replays your local, unpushed commits on top of** the updated upstream.

```text
git pull (merge)            git pull --rebase
A---B---C origin/main       A---B---C---D' main
     \   \
      D---M main
```

- Avoids noisy "Merge branch 'main' of github.com:..." commits.
- Keeps history linear.
- It only rewrites your own unpushed commits, so it is safe.

```bash
git pull --rebase
git pull --rebase --autostash                # stash local edits, pull, re-apply them
git config --global pull.rebase true
git config --global rebase.autoStash true
```

On conflicts: fix files, `git add`, `git rebase --continue` (or `git rebase --abort`).

## What does git push -u do?

`-u` (`--set-upstream`) pushes the branch **and** records the remote branch as its upstream, so later `git push`, `git pull` and `git status` work without arguments.

```bash
git switch -c feature/invoice
git push -u origin feature/invoice    # first push
git push                              # afterwards
git push origin HEAD                  # push the current branch to the same name
git config --global push.autoSetupRemote true   # Git 2.37+: plain "git push" sets upstream on first push
```

`push.default=simple` (the default) pushes the current branch only to its upstream of the same name.

## What is the difference between git push --force and --force-with-lease?

Both overwrite the remote branch with your local one, needed after rewriting history (rebase, amend, reset).

| | `--force` (`-f`) | `--force-with-lease` |
|---|---|---|
| Check before overwriting | None | Remote branch must still be where your `origin/<branch>` says it is |
| If a teammate pushed meanwhile | Their commits are **silently lost** | Push is **rejected** |

```bash
git push --force-with-lease
git push --force-with-lease --force-if-includes   # Git 2.30+: also guards against background fetches
git push --force-with-lease=feature/x:3f9c2ab     # require an exact expected remote SHA
```

Caveat: if something (an IDE, a cron job) runs `git fetch` in the background, `origin/<branch>` is updated without you integrating it and the lease passes. `--force-if-includes` closes that gap by checking that the remote tip is in your reflog.

Never force-push to `main` or other shared branches; protect them so the server rejects it.

## What is the difference between a fork and a clone?

| | Clone | Fork |
|---|---|---|
| What | A Git operation: copy a repository to your machine | A hosting-platform feature: a server-side copy under your account |
| Where | Local | On GitHub/GitLab/Bitbucket |
| Purpose | Work on code locally | Contribute without write access to the original; experiment independently |
| Linked to original | Through the `origin` remote | Platform keeps the relationship, so you can open PRs back to it |

Typical open-source flow: fork on the platform, clone **your fork**, add the original as `upstream`, push branches to your fork, open a pull request to upstream. Inside a company, teams usually skip forks and push branches to the shared repository.

## What is a pull request, and what makes a good code review?

A **pull request** (GitHub, Bitbucket) or **merge request** (GitLab) asks to merge a branch into another. It is the place for discussion, review, CI checks and approvals before the merge.

Typical flow:

```bash
git switch -c feature/order-limits
# commit work
git push -u origin feature/order-limits
gh pr create --fill --base main      # or open it in the web UI
# address feedback with more commits, then merge (merge / squash / rebase per policy)
```

A good PR:

- is **small and focused** (a few hundred lines at most), with a clear title and description: what, why, how to test, screenshots, linked ticket;
- passes CI (build, tests, lint, security scans) before review;
- is kept up to date with the target branch.

A good review checks correctness, design, tests, security, readability and naming; comments are specific and kind, and distinguish blocking issues from nits. Automate style checks so humans focus on logic.

## How do you keep your fork in sync with the upstream repository?

```bash
git remote add upstream https://github.com/original/project.git   # once
git fetch upstream
git switch main
git merge --ff-only upstream/main      # or: git rebase upstream/main
git push origin main

# bring a feature branch up to date
git switch feature/x
git rebase main                        # then: git push --force-with-lease
```

Keep your fork's `main` as a clean mirror of upstream and do all work on feature branches; then syncing is always a fast-forward. GitHub also offers a "Sync fork" button and `gh repo sync`.

## Your push is rejected as "non-fast-forward". What happened, and how do you fix it?

```text
 ! [rejected]        main -> main (non-fast-forward)
error: failed to push some refs to 'github.com:acme/shop.git'
hint: Updates were rejected because the tip of your current branch is behind
hint: its remote counterpart.
```

Someone else pushed commits that you do not have. Pushing would discard them, so the server refuses. (The variant "(fetch first)" means the same thing: the remote has work you do not have locally.)

Fix: integrate their work, then push.

```bash
git pull --rebase        # or: git fetch && git rebase origin/main  (or merge)
# resolve conflicts if any, run tests
git push
```

Do **not** "fix" it with `--force` on a shared branch. If the rejection is because **you** rewrote your own feature branch (rebase/amend), then `git push --force-with-lease` is correct.

## What is a shallow clone, and when would you use it?

A **shallow clone** fetches only the most recent part of history.

```bash
git clone --depth 1 https://github.com/acme/shop.git        # only the latest commit
git clone --depth 1 --branch v2.3.0 --single-branch <url>    # one tag/branch only
git fetch --depth=50          # deepen later
git fetch --unshallow         # convert to a full clone
```

Use it in CI builds or when you only need the current code. Limits: `git log`, `blame`, `bisect` and `describe` see truncated history, and merges against old bases may fail.

Alternatives for large repos:

```bash
git clone --filter=blob:none <url>   # partial (blobless) clone: full history, file contents fetched on demand
git sparse-checkout set services/billing libs/common   # check out only some directories
```

## Submodules vs subtrees: what is the difference?

Both embed another repository inside yours.

| | Submodule | Subtree |
|---|---|---|
| Stores | A pointer (commit SHA) to the other repo, plus `.gitmodules` | The other repo's files (and optionally history) copied into a directory |
| Clone | Needs `--recurse-submodules` or `git submodule update --init` | Nothing extra; it is just files |
| Updating | Explicit: bump the pinned commit | `git subtree pull` |
| Contributing back | Commit inside the submodule and push it | `git subtree push` (more awkward) |
| Pitfalls | Detached HEADs, forgotten updates, confusing for newcomers | Larger repo, mixed history |

```bash
git submodule add https://github.com/acme/ui-kit.git libs/ui-kit
git clone --recurse-submodules <url>
git submodule update --init --recursive
git submodule update --remote          # move to the latest commit of the tracked branch

git subtree add --prefix=libs/ui-kit https://github.com/acme/ui-kit.git main --squash
git subtree pull --prefix=libs/ui-kit https://github.com/acme/ui-kit.git main --squash
```

Often a package manager (Maven, npm) dependency is simpler than either.

## What is git worktree, and when is it useful?

`git worktree` lets one repository have **several working directories**, each with a different branch checked out, sharing the same object database.

Scenario: you are mid-feature and need to fix a production bug, without stashing or cloning again.

```bash
git worktree add ../shop-hotfix -b hotfix/npe origin/main   # new dir on a new branch
cd ../shop-hotfix   # fix, commit, push
git worktree list
git worktree remove ../shop-hotfix
git worktree prune     # clean up records of manually deleted worktrees
```

Benefits: no stash juggling, no second clone, fast to create. Also handy for reviewing a PR or running a long test suite on one branch while coding on another. A branch can be checked out in only one worktree at a time.

## How do you check out a colleague's branch or a pull request locally?

```bash
git fetch origin
git switch feature/login        # creates a local branch tracking origin/feature/login
# explicit form:
git switch -c feature/login --track origin/feature/login
```

For a pull request:

```bash
gh pr checkout 123                             # GitHub CLI
git fetch origin pull/123/head:pr-123          # GitHub ref for a PR
git switch pr-123
```

On GitLab the equivalent ref is `merge-requests/<id>/head`.
