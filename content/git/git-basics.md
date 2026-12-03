---
title: Git Basics
order: 1
---

## What is Git, and how does a distributed version control system differ from a centralized one?

**Git** is a distributed version control system (VCS) that records snapshots of a project over time, so you can see history, branch, merge and roll back.

| | Centralized (SVN, Perforce) | Distributed (Git, Mercurial) |
|---|---|---|
| Repository | One central server holds the history | Every clone holds the **full history** |
| Offline work | Most operations need the server | Commit, branch, diff, log all work offline |
| Speed | Network round trip for history operations | Local, so very fast |
| Single point of failure | Server loss can mean history loss | Any clone can restore the repository |
| Branching | Often heavyweight (directory copies) | Cheap: a branch is just a pointer |

In practice teams still agree on a "central" remote (GitHub, GitLab, Bitbucket) for collaboration, but that is a convention, not a technical requirement.

## Explain the working tree, the staging area (index) and the repository.

Git has three main areas a change moves through:

- **Working tree**: the files you see and edit on disk, checked out from one commit.
- **Staging area / index** (`.git/index`): the proposed content of the **next commit**. You choose exactly what goes in with `git add`.
- **Repository** (`.git/` directory): the object database (commits, trees, blobs, tags) plus refs such as branches and tags.

```bash
# edit file  ->  working tree changed
git add app.py         # working tree -> index
git commit -m "Fix X"  # index -> new commit in the repository
git restore --staged app.py   # index -> back to HEAD version (unstage)
git restore app.py            # working tree -> back to index version (discard edit)
```

The index lets you craft focused commits: stage only some files, or only some hunks with `git add -p`.

## What is a commit, and what is the SHA?

A **commit** is an immutable snapshot of the whole project plus metadata. It stores:

- a pointer to a **tree** (the root directory snapshot)
- zero or more **parent** commits (zero for the first commit, two or more for a merge)
- **author** and **committer** (name, email, timestamp)
- the commit **message**

The **SHA** (object ID) is a hash of that content: SHA-1 by default (40 hex characters), with SHA-256 repositories available via `git init --object-format=sha256`. Because the hash covers the parent IDs, changing any commit changes its ID and the ID of every descendant. That is why history rewriting (amend, rebase) produces **new** commits.

```bash
git rev-parse HEAD          # full ID of the current commit
git log -1 --format=%h      # abbreviated ID, e.g. 3f9c2ab
git cat-file -p HEAD        # raw commit: tree, parent, author, committer, message
```

## What are Git's object types (blob, tree, commit, tag)?

Git is a content-addressed object store with four object types:

| Object | Stores |
|---|---|
| **blob** | File contents only (no name, no permissions) |
| **tree** | A directory listing: names, modes and IDs of blobs and sub-trees |
| **commit** | A root tree ID, parent IDs, author, committer and message |
| **tag** | An **annotated** tag: target object ID, tagger, date, message, optional signature |

Identical file contents are stored once as a single blob, no matter how many commits or paths use them. Objects are stored loose under `.git/objects/` and compressed into **packfiles** (with delta compression) by `git gc` / `git maintenance`.

```bash
git cat-file -t 3f9c2ab     # type: commit
git cat-file -p HEAD^{tree} # list the root tree
git ls-tree -r HEAD         # every blob in the current commit
```

## What is HEAD? What is a detached HEAD, and how do you get out of it?

**HEAD** is a pointer to what you currently have checked out. Normally it is a **symbolic ref** to a branch (`.git/HEAD` contains `ref: refs/heads/main`), so a new commit moves that branch forward.

A **detached HEAD** means HEAD points directly at a commit instead of a branch. It happens when you check out a tag, a commit ID or a remote-tracking branch:

```bash
git switch --detach v1.4.0   # explicit
git checkout 3f9c2ab         # older syntax, detaches implicitly
```

You can look around and even commit, but new commits belong to no branch and become unreachable (and eventually garbage-collected) once you switch away.

To keep the work, create a branch where you are:

```bash
git switch -c fix/from-tag   # or: git checkout -b fix/from-tag
```

If you already switched away, find the commit in `git reflog` and run `git branch rescue <sha>`. To simply leave without keeping anything: `git switch main`.

## What is the difference between git init and git clone?

| | `git init` | `git clone <url>` |
|---|---|---|
| Purpose | Start a new, empty repository | Copy an existing repository |
| History | None | Full history (unless shallow) |
| Remote | None configured | `origin` pointing at the URL |
| Branches | Unborn default branch | Remote-tracking branches (`origin/*`) plus the default branch checked out and tracking `origin/<default>` |

```bash
git init -b main my-app                      # new repo with "main" as initial branch
git config --global init.defaultBranch main  # make that the default

git clone git@github.com:acme/shop.git       # into ./shop
git clone https://github.com/acme/shop.git shop-v2 --branch release/2.0
```

## Walk through the basic add, commit and status workflow. What is the difference between git add ., git add -A and git add -u?

```bash
git status            # what is modified, staged, untracked
git status -s         # short form: "M " staged, " M" unstaged, "??" untracked
git add src/Order.java
git add -p            # interactively stage individual hunks
git commit -m "Validate order quantity"
git commit -am "Quick fix"   # stage all TRACKED modified files and commit (skips untracked)
```

| Command | New (untracked) files | Modified | Deleted | Scope |
|---|---|---|---|---|
| `git add .` | Yes | Yes | Yes | Current directory and below |
| `git add -A` | Yes | Yes | Yes | Whole working tree |
| `git add -u` | **No** | Yes | Yes | Tracked files only |

Good practice: review with `git status` and `git diff --staged` before committing, and keep each commit to one logical change.

## What is the difference between git diff and git diff --staged?

| Command | Compares | Shows |
|---|---|---|
| `git diff` | Index vs working tree | **Unstaged** changes |
| `git diff --staged` (alias `--cached`) | HEAD vs index | **Staged** changes, i.e. what will be committed |
| `git diff HEAD` | HEAD vs working tree | All uncommitted changes |
| `git diff main..feature` | Two commits | Difference between the branch tips |
| `git diff main...feature` | Merge base vs `feature` | What `feature` changed since it branched off |

```bash
git diff --stat              # summary of files and lines changed
git diff --name-only HEAD~3  # files changed in the last 3 commits
git diff -w                  # ignore whitespace
git diff main -- src/api/    # limit to a path
```

## How does .gitignore work, and how do you stop tracking a file that is already committed?

`.gitignore` lists patterns of **untracked** files Git should not show or add:

```text
# build output
target/
*.log
.env
# negation: do track this one
!.env.example
# leading slash: only at the repo root
/config.local
```

Comments must be on their own line: a trailing `# ...` would become part of the pattern.

Ignore rules come from `.gitignore` files (per directory, committed), `.git/info/exclude` (local, not shared) and a global file (`core.excludesFile`, e.g. for `.DS_Store` or IDE folders).

`.gitignore` has **no effect on files that are already tracked**. To stop tracking one while keeping it on disk:

```bash
echo ".env" >> .gitignore
git rm --cached .env          # use -r for a directory
git commit -m "Stop tracking .env"
git check-ignore -v .env      # shows which rule ignores it
```

The file is still in older commits; if it contained secrets, rotate them and purge history. For local-only edits to a tracked file you do not want to commit, `git update-index --skip-worktree <file>` is an option, but a template file (`config.example`) is usually cleaner.

## Which git log options do you use most?

```bash
git log --oneline                       # one line per commit
git log --oneline --graph --all         # ASCII graph of all branches
git log -n 5 -p                         # last 5 commits with patches
git log --stat                          # files changed per commit
git log --author="alice" --since="2 weeks ago"
git log --grep="JIRA-123"               # search commit messages
git log -S "calculateTax"               # commits that added/removed this string (pickaxe)
git log --follow -- src/Billing.java    # history of a file, across renames
git log main..feature                   # commits on feature not yet on main
git log --format="%h %an %ar %s"        # custom format
```

A popular alias: `git config --global alias.lg "log --oneline --graph --decorate --all"`.

## What does git show do?

`git show` displays an object. For a commit it prints the metadata, message and the **patch** it introduced.

```bash
git show                      # the HEAD commit
git show 3f9c2ab --stat       # files changed in a commit
git show v1.4.0               # tag info (annotated) plus the tagged commit
git show HEAD~2:src/App.java  # a file's content as of a given commit
git show main:README.md > /tmp/old-readme.md
```

## What is the difference between lightweight and annotated tags?

A **tag** is a named, normally immutable pointer to a commit, used to mark releases.

| | Lightweight | Annotated |
|---|---|---|
| What it is | Just a ref to a commit | A full **tag object** |
| Metadata | None | Tagger, date, message |
| Signable | No | Yes (`git tag -s`) |
| Used by `git describe` by default | No | Yes |
| Typical use | Private, temporary markers | **Releases** |

```bash
git tag wip-experiment                         # lightweight
git tag -a v1.4.0 -m "Release 1.4.0"           # annotated
git tag -a v1.3.1 9fceb02 -m "Hotfix"          # tag an older commit
git tag -l "v1.4.*"                            # list
git push origin v1.4.0                         # tags are not pushed by default
git push --follow-tags                         # push annotated tags reachable from pushed commits
git tag -d v1.4.0 && git push origin --delete v1.4.0   # delete locally and remotely
```

Avoid moving or deleting a tag others have already fetched: create a new version instead.

## What are the Git configuration levels?

| Level | Flag | Location | Scope |
|---|---|---|---|
| System | `--system` | `/etc/gitconfig` (or under the install prefix) | All users on the machine |
| Global | `--global` | `~/.gitconfig` or `~/.config/git/config` | Current user |
| Local | `--local` (default when writing) | `.git/config` | One repository |
| Worktree | `--worktree` | `.git/config.worktree` | One worktree (needs `extensions.worktreeConfig`) |

More specific levels override broader ones.

```bash
git config --global user.name "Alice Doe"
git config --global user.email "alice@example.com"
git config user.email "alice@work.example"     # this repo only
git config --list --show-origin                # every value and the file it came from
git config --get pull.rebase
```

Use `includeIf` in `~/.gitconfig` to apply a work email to every repo under a directory:

```text
[includeIf "gitdir:~/work/"]
    path = ~/.gitconfig-work
```
