---
title: Branching & Merging
order: 2
---

## What is a branch in Git?

A **branch** is a lightweight, movable **pointer to a commit**: a file under `.git/refs/heads/` (or in `packed-refs`) containing a commit ID. Creating a branch costs almost nothing; no files are copied.

- When you commit on a branch, the branch pointer moves to the new commit.
- **HEAD** tells Git which branch is current.
- History is a graph of commits; branches are just names for some of its tips.

```bash
git branch                 # local branches, * marks current
git branch -a              # include remote-tracking branches
git branch -vv             # last commit and upstream for each branch
git branch --merged main   # branches whose work is already in main
```

## How do you create and switch branches?

`git switch` (Git 2.23+) is the dedicated command for changing branches; `git checkout` still works but also restores files, which makes it easy to misuse.

```bash
git switch feature/login            # switch to an existing branch
git switch -c feature/login         # create and switch (= git checkout -b feature/login)
git switch -c hotfix/42 v1.4.0      # create from a tag or commit
git switch -c feature/x origin/feature/x   # local branch tracking a remote one
git switch -                        # back to the previous branch
git branch feature/later            # create without switching
```

If you have uncommitted changes that conflict with the target branch, Git refuses to switch. Commit, stash (`git stash`), or carry the changes to a new branch with `git switch -c`.

## What is the difference between a fast-forward merge and a three-way merge?

**Fast-forward**: the target branch has no commits of its own since the feature branched off, so Git just moves the pointer forward. No merge commit is created and history stays linear.

```text
before:  A---B  main
              \
               C---D  feature
after:   A---B---C---D  main, feature
```

**Three-way merge**: both branches have new commits. Git uses three snapshots: the **merge base** (common ancestor), and the two tips. It combines the changes and creates a **merge commit** with two parents.

```text
         A---B---E  main
              \   \
               C---D---M  (M = merge commit, parents E and D)
```

```bash
git switch main
git merge feature            # fast-forwards if possible, otherwise three-way
git merge --ff-only feature  # fail instead of creating a merge commit
git merge-base main feature  # show the common ancestor
```

## What does git merge --no-ff do, and why would you use it?

`--no-ff` forces a **merge commit** even when a fast-forward is possible.

```bash
git switch main
git merge --no-ff feature/payment -m "Merge feature/payment"
```

Why:

- Preserves the fact that a group of commits was developed together as a feature.
- The whole feature can be reverted with a single `git revert -m 1 <merge-commit>`.
- `git log --first-parent main` then shows one entry per merged feature.

Downside: more merge commits and a busier graph. Git Flow uses `--no-ff`; teams that prefer linear history use rebase or squash merges instead.

## How does a merge conflict happen, and how do you resolve it?

A conflict happens when both sides changed the **same lines** of a file (or one side edited a file the other deleted or renamed) and Git cannot decide automatically. Git pauses the merge and marks the file:

```text
<<<<<<< HEAD
int timeoutSeconds = 30;
=======
int timeoutSeconds = 60;
>>>>>>> feature/retry
```

- Between `<<<<<<< HEAD` and `=======`: your current branch's version ("ours").
- Between `=======` and `>>>>>>>`: the incoming branch's version ("theirs").

Resolution steps:

```bash
git status                                  # lists "both modified" files
git diff --name-only --diff-filter=U        # only the conflicted paths
# edit each file: keep the right code, delete ALL markers
git add src/Config.java                     # mark resolved
git merge --continue                        # or: git commit
```

Useful helpers:

```bash
git checkout --ours  path/file   # take our version entirely (git restore --ours also works)
git checkout --theirs path/file  # take their version entirely
git mergetool                    # open a configured merge tool
git config --global merge.conflictStyle zdiff3   # also show the base version in markers
git config --global rerere.enabled true          # reuse recorded resolutions
```

After resolving, build and run tests: a textually clean merge can still be semantically wrong. Note that during a **rebase**, "ours" is the branch being rebased onto and "theirs" is your commit being replayed.

## How do you abort a merge, rebase or cherry-pick that is in progress?

```bash
git merge --abort         # restore the pre-merge state
git rebase --abort        # return the branch to where it was before the rebase
git cherry-pick --abort
git revert --abort
```

`--abort` tries to restore your pre-operation state, so commit or stash unrelated local edits before starting a merge.

If the merge was already **committed** but not pushed: `git reset --hard ORIG_HEAD` (or `HEAD~1`). If it was pushed, revert it instead: `git revert -m 1 <merge-sha>`.

## Merge vs rebase: what is the difference, and when would you use each?

Both integrate changes from one branch into another.

- **Merge** joins histories with a merge commit; existing commits are untouched.
- **Rebase** replays your commits on top of another base, creating **new commits** with new IDs and a linear history.

```bash
# merge main into feature
git switch feature && git merge main

# rebase feature onto main
git switch feature && git rebase main
git rebase --onto main old-base feature   # move only commits after old-base onto main
```

| | Merge | Rebase |
|---|---|---|
| History | True record, includes merge commits | Linear, easier to read and bisect |
| Rewrites commits | No | Yes (new SHAs) |
| Safe on shared branches | Yes | Only on branches nobody else uses |
| Conflicts | Resolved once, in the merge commit | May need resolving per replayed commit |
| Context | Shows when integration happened | Loses the original branching point |

Common team practice: rebase your **private** feature branch on `main` to keep it current and clean, then merge it via a pull request (merge commit, squash or rebase merge, per team policy).

## What is the golden rule of rebasing?

**Never rebase commits that exist outside your repository and that others may have based work on.**

Rebasing rewrites commits. If you rebase a shared branch and force-push, collaborators still have the old commits; their next pull duplicates commits or produces confusing conflicts, and work can be lost.

- Rebasing your own unpushed commits: always fine.
- Rebasing your own pushed feature branch that only you use: fine, then `git push --force-with-lease`.
- Rebasing `main`, `develop` or a branch teammates commit to: do not.

## How do you use interactive rebase to squash, reword, fixup or drop commits?

```bash
git rebase -i HEAD~4        # edit the last 4 commits
git rebase -i main          # edit everything on this branch since main
```

Git opens a todo list, **oldest commit first**:

```text
pick 1a2b3c4 Add order endpoint
pick 5d6e7f8 Fix typo
pick 9a0b1c2 WIP
pick 3d4e5f6 Add tests
```

| Command | Effect |
|---|---|
| `pick` (p) | Keep the commit as is |
| `reword` (r) | Keep the changes, edit the message |
| `edit` (e) | Stop after this commit to amend or split it |
| `squash` (s) | Meld into the previous commit and combine both messages |
| `fixup` (f) | Meld into the previous commit and discard this message |
| `drop` (d) | Remove the commit (or delete the line) |
| `exec` (x) | Run a shell command, e.g. tests |

Reorder by moving lines. Save and close to run; resolve conflicts with `git add` + `git rebase --continue`, or `git rebase --abort`.

Autosquash workflow:

```bash
git commit --fixup=1a2b3c4            # creates "fixup! Add order endpoint"
git rebase -i --autosquash main       # fixup commits are moved and marked automatically
```

Only rewrite commits that are not shared, then push with `--force-with-lease`.

## What is a squash merge, and how does it compare with a merge commit and a rebase merge?

A **squash merge** takes all the changes from a branch and applies them as **one new commit** on the target, with no merge commit and no link to the original commits.

```bash
git switch main
git merge --squash feature/search   # stages the combined changes, does not commit
git commit -m "feat(search): add full-text search"
```

| Strategy (as on GitHub/GitLab) | Result on main |
|---|---|
| **Merge commit** | All feature commits plus a merge commit |
| **Squash and merge** | One commit per PR; clean, easy to revert |
| **Rebase and merge** | Feature commits replayed linearly, no merge commit |

Caveat: after a squash merge, Git does not see the branch as merged, so `git branch -d` refuses and you need `git branch -D`. Do not keep committing on a branch after it was squash-merged; start a new branch from `main`.

## What does git cherry-pick do, and when would you use it?

`git cherry-pick` applies the changes of one or more existing commits as **new commits** on the current branch.

Typical uses: backporting a bug fix to a release branch, or rescuing a commit made on the wrong branch.

```bash
git switch release/2.3
git cherry-pick -x 4f1e2d3          # -x appends "(cherry picked from commit ...)"
git cherry-pick a1b2c3d^..f6e5d4c   # a range, inclusive of a1b2c3d
git cherry-pick -n 4f1e2d3          # apply without committing
git cherry-pick -m 1 <merge-sha>    # pick a merge commit relative to its first parent
git cherry-pick --continue          # after resolving conflicts (or --skip / --abort)
```

Overusing cherry-pick between long-lived branches creates duplicate commits with different IDs; prefer merging when whole branches should converge.

## How do you delete local and remote branches?

```bash
git branch -d feature/login        # safe: refuses if not merged
git branch -D feature/login        # force delete (unmerged work becomes reachable only via reflog)
git push origin --delete feature/login   # delete on the remote (older form: git push origin :feature/login)
git fetch --prune                  # remove stale origin/* refs for branches deleted on the remote
git config --global fetch.prune true
```

You cannot delete the branch you are currently on; switch away first. Cleaning up merged branches:

```bash
git branch --merged main | grep -vE '^\*|^[[:space:]]*(main|develop)$' | xargs git branch -d
```

## How do you rename a branch, locally and on the remote?

```bash
git branch -m new-name               # rename the current branch
git branch -m old-name new-name      # rename another branch

# remotes cannot rename: push the new name, delete the old one
git push -u origin new-name
git push origin --delete old-name
```

For a default branch (for example `master` to `main`), also change the default branch in the hosting settings, update branch protection and CI, and have teammates run:

```bash
git fetch origin --prune
git branch -m master main
git branch -u origin/main main
git remote set-head origin -a
```

## What are tracking (upstream) branches?

A local branch can have an **upstream**: a remote-tracking branch such as `origin/feature/login`. Then:

- `git pull` and `git push` with no arguments know where to go.
- `git status` shows "ahead 2, behind 1".
- `@{u}` (or `@{upstream}`) refers to it.

```bash
git push -u origin feature/login                   # push and set upstream
git branch -u origin/feature/login                 # set upstream for the current branch
git branch -vv                                     # show upstreams and ahead/behind
git log @{u}..                                     # commits not yet pushed
git branch --unset-upstream
git config --global push.autoSetupRemote true      # Git 2.37+: plain "git push" sets upstream automatically
```

Checking out a branch that exists only on the remote (`git switch feature/login`) creates a local branch that tracks `origin/feature/login` automatically, as long as only one remote has that name.
