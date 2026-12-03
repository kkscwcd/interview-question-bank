---
title: Undoing Changes & History
order: 3
---

## Explain git reset --soft, --mixed and --hard.

`git reset <commit>` moves the **current branch** (and HEAD) to `<commit>`. The mode decides what happens to the index and working tree:

| Mode | Branch / HEAD | Index (staging) | Working tree | Typical use |
|---|---|---|---|---|
| `--soft` | Moved | Unchanged | Unchanged | Redo the last commits: changes stay **staged** |
| `--mixed` (default) | Moved | Reset to target | Unchanged | Uncommit and unstage: changes stay as **unstaged edits** |
| `--hard` | Moved | Reset to target | Reset to target | Throw away commits **and** uncommitted changes |

```bash
git reset --soft HEAD~1    # undo last commit, keep it staged (e.g. to recommit differently)
git reset HEAD~3           # squash-by-hand: uncommit 3 commits, then re-add and commit
git reset --hard origin/main   # make the branch identical to the remote
git reset --keep HEAD~1    # like --hard but aborts instead of losing uncommitted edits
```

`--hard` deletes uncommitted work permanently (committed work can still be found with `git reflog`). Resetting commits that were already pushed rewrites shared history; use `git revert` there.

## What is the difference between git revert and git reset?

| | `git revert <sha>` | `git reset <sha>` |
|---|---|---|
| How | Adds a **new commit** that applies the inverse change | Moves the branch pointer backwards |
| History | Preserved, append-only | Rewritten: commits disappear from the branch |
| Safe for pushed/shared branches | **Yes** | No (needs a force push) |
| Granularity | Any commit(s) anywhere in history | Everything after the target |

```bash
git revert 4f1e2d3              # opens editor for the revert message
git revert --no-edit HEAD       # revert the last commit
git revert -n a1b2c3d e5f6a7b   # stage several reverts, then commit once
git revert HEAD~3..HEAD         # revert the last 3 commits (one revert commit each)
```

Rule of thumb: **reset** for local, unpublished commits; **revert** for anything others may have pulled.

## How do you discard local changes to a file, or restore a file from an older commit?

`git restore` (Git 2.23+) is the dedicated command; `git checkout -- <file>` is the older equivalent.

```bash
git restore src/App.java                    # discard unstaged edits (back to the index version)
git restore --staged --worktree src/App.java   # discard staged and unstaged edits (back to HEAD)
git restore --source=3f9c2ab src/App.java   # take the file as it was in a given commit
git restore --source=main~5 -- docs/         # a whole directory
git restore .                               # discard all unstaged changes

# older equivalents
git checkout -- src/App.java
git checkout 3f9c2ab -- src/App.java        # also stages the result
```

Discarded uncommitted changes cannot be recovered by Git, so check with `git diff` first. To remove untracked files, use `git clean`.

## How do you unstage a file?

```bash
git restore --staged src/App.java   # modern
git reset HEAD src/App.java         # older equivalent (or simply: git reset src/App.java)
git restore --staged .              # unstage everything
git reset -p                        # unstage individual hunks
```

The edits stay in your working tree; only the index entry is reset to the HEAD version. In a brand-new repository with no commits yet, use `git rm --cached <file>`.

## How do you change the last commit (message or content)?

```bash
git commit --amend -m "Fix: validate order quantity"   # change the message

git add forgotten-file.java
git commit --amend --no-edit       # add changes, keep the message

git commit --amend --reset-author --no-edit   # fix author after changing user.email
```

`--amend` does not edit the commit in place: it creates a **new commit** with a new SHA that replaces the old one on the branch. If the old commit was already pushed, you must `git push --force-with-lease`, so only amend pushed commits on branches that are yours alone. To change older commits, use `git rebase -i` with `reword` or `edit`.

## You pushed a bad commit to a shared branch. How do you undo it safely?

Use **revert**, which adds a new commit and does not rewrite history:

```bash
git switch main
git pull
git revert <bad-sha>      # creates "Revert '...'"
git push
```

For a bad **merge commit**, say which parent is the mainline (usually 1, the branch you merged into):

```bash
git revert -m 1 <merge-sha>
```

Note: after reverting a merge, merging the same branch again will not bring back the reverted changes, because Git considers those commits already merged. Revert the revert (`git revert <revert-sha>`) first, then merge the new fixes.

Only use `reset` + force push when the branch is yours alone or the team explicitly agrees, and even then prefer `--force-with-lease`.

## You ran git reset --hard and lost commits. How do you get them back?

Use the **reflog**, a local log of every position HEAD and each branch has had:

```bash
git reflog
# 3f9c2ab HEAD@{0}: reset: moving to HEAD~3
# 8d7e6f5 HEAD@{1}: commit: Add invoice export
# ...
git reset --hard HEAD@{1}       # move the branch back
# or, more cautiously, put a branch on it first:
git branch rescue 8d7e6f5
```

Other helpers:

- `ORIG_HEAD` is set by reset, merge and rebase to the previous tip: `git reset --hard ORIG_HEAD`.
- `git reflog show feature/x` shows one branch's history.
- `git fsck --lost-found` lists dangling commits, for example a dropped stash.

Limits: the reflog is **local only** (not pushed or cloned), and entries expire (by default 90 days, 30 days for unreachable commits) before `git gc` can prune the objects. **Uncommitted** changes discarded by `--hard` are not in the reflog.

## How do you recover a deleted branch?

When you delete a branch, Git prints its last commit:

```bash
git branch -D feature/search
# Deleted branch feature/search (was 1a2b3c4).
git branch feature/search 1a2b3c4        # recreate it
```

If that output is gone:

```bash
git reflog | grep "feature/search"       # e.g. "checkout: moving from feature/search to main"
git switch -c feature/search <sha>
```

If the branch had been pushed, it may still exist on the remote or as a remote-tracking ref: `git switch -c feature/search origin/feature/search`. Hosting platforms also often offer "Restore branch" on a merged or closed pull request.

## How does git stash work?

`git stash` saves uncommitted changes (staged and unstaged) on a stack and returns you to a clean working tree, for example to switch branches quickly.

```bash
git stash                         # same as: git stash push
git stash push -m "wip: retry logic"
git stash -u                      # include untracked files (--include-untracked)
git stash -a                      # include untracked and ignored files (--all)
git stash push -- src/Retry.java  # stash only specific paths
git stash push --staged           # stash only what is staged (Git 2.35+)
git stash push --keep-index       # stash but leave staged changes in place

git stash list                    # stash@{0}: On main: wip: retry logic
git stash show -p stash@{1}       # see what is inside
git stash pop                     # apply the latest stash and remove it
git stash apply stash@{1}         # apply but keep it on the stack
git stash drop stash@{1}
git stash clear                   # remove all stashes
git stash branch fix/retry stash@{0}   # new branch from the stash's base, then apply it
```

| | `pop` | `apply` |
|---|---|---|
| Applies changes | Yes | Yes |
| Removes the stash | Yes, if it applied cleanly | No |

If `pop` hits a conflict, the stash is **not** dropped: resolve, then `git stash drop`. Stashes are local and easy to forget; for anything longer-lived, a WIP commit on a branch is safer.

## How do you remove a file (for example a large binary) from the entire history?

Use **git filter-repo** (the officially recommended replacement for the deprecated `git filter-branch`; installed separately, e.g. `pip install git-filter-repo` or `brew install git-filter-repo`).

```bash
git clone git@github.com:acme/shop.git shop-clean   # work on a fresh clone
cd shop-clean
git filter-repo --path assets/video.mp4 --invert-paths   # drop one file everywhere
git filter-repo --strip-blobs-bigger-than 50M            # or drop all large blobs

# filter-repo removes "origin" as a safety measure; add it back and force-push everything
git remote add origin git@github.com:acme/shop.git
git push origin --force --all
git push origin --force --tags
```

Consequences:

- **Every commit ID changes** from the first affected commit onwards.
- Collaborators must re-clone (or carefully rebase onto the new history); old clones and forks still contain the file.
- Temporarily lift branch protection to allow the force push, and coordinate a freeze.

An alternative is **BFG Repo-Cleaner** (`bfg --delete-files video.mp4`, `bfg --strip-blobs-bigger-than 50M`), followed by `git reflog expire --expire=now --all && git gc --prune=now --aggressive`.

## You accidentally committed an API key. What do you do?

**1. Treat it as compromised: revoke or rotate the secret first.** Once pushed, assume it has been copied (bots scan public repositories within minutes). Rewriting history does not undo exposure.

**2. Clean it up depending on how far it went:**

```bash
# not pushed yet, last commit
git rm --cached .env && echo ".env" >> .gitignore
git add .gitignore
git commit --amend --no-edit

# not pushed yet, older commit: edit it with interactive rebase
git rebase -i <sha>^              # mark the commit as "edit", fix, then:
git commit --amend --no-edit && git rebase --continue
```

If it was pushed, purge it from all history with filter-repo and force-push:

```bash
# replace the literal value everywhere (file: one secret per line)
echo 'sk_live_abc123==>REDACTED' > replacements.txt
git filter-repo --replace-text replacements.txt
# or remove the file entirely
git filter-repo --path .env --invert-paths
```

**3.** Ask the hosting provider to purge cached views and pull request refs if needed, have collaborators re-clone, and add prevention: `.gitignore`, secret scanning with push protection, and a pre-commit scanner such as gitleaks.

## What does git clean do?

`git clean` deletes **untracked** files from the working tree. It is irreversible, so always dry-run first.

```bash
git clean -n        # dry run: show what would be removed
git clean -f        # remove untracked files (-f is required by default)
git clean -fd       # also untracked directories
git clean -fdx      # also ignored files (build output, .env): a "factory reset"
git clean -fX       # remove ONLY ignored files
git clean -i        # interactive
```

A full reset to the last commit: `git reset --hard && git clean -fd`.

## How do you find the commit that introduced a bug?

Use **git bisect**, a binary search through history. With 1,000 commits you need about 10 tests.

```bash
git bisect start
git bisect bad                 # current commit is broken
git bisect good v2.3.0         # this release was fine
# Git checks out a commit in the middle; test it, then:
git bisect good                # or: git bisect bad, or git bisect skip (cannot test)
# ...repeat until Git prints "<sha> is the first bad commit"
git bisect reset               # return to where you started
```

Automate it with a script or test command:

```bash
git bisect start HEAD v2.3.0
git bisect run ./mvnw -q test -Dtest=InvoiceTest
```

Exit code 0 means good, 125 means skip, any other code from 1 to 127 means bad. Bisect works best with small commits that each build and pass tests.

## How do you find who changed a line, and why?

```bash
git blame src/Billing.java              # last commit, author and date for every line
git blame -L 40,60 src/Billing.java     # only lines 40-60
git blame -w -C src/Billing.java        # ignore whitespace, detect lines moved/copied from other files
git blame --ignore-revs-file .git-blame-ignore-revs src/Billing.java   # skip formatting commits
```

Then read the commit with `git show <sha>` for the full context (and linked ticket or PR).

Related history searches:

```bash
git log -S "applyDiscount" --oneline     # commits that added or removed the string
git log -G "timeout[[:space:]]*=" --oneline   # commits whose diff matches a regex
git log -L :applyDiscount:src/Billing.java   # evolution of one function
git log --follow -p -- src/Billing.java  # file history across renames
```

Set `git config blame.ignoreRevsFile .git-blame-ignore-revs` so bulk reformatting commits do not hide the real authors. Use blame to find context, not to assign fault.
