---
title: Workflows & Best Practices
order: 5
---

## Compare Git Flow, GitHub Flow and trunk-based development.

| | Git Flow | GitHub Flow | Trunk-based development |
|---|---|---|---|
| Long-lived branches | `main` + `develop` | `main` only | `main` (trunk) only |
| Short-lived branches | `feature/*`, `release/*`, `hotfix/*` | Feature branches + PR | Very short (hours to a day or two) or direct commits to trunk |
| Releases | Release branches, tagged on `main` | Deploy `main` after every merge | Continuous; release from trunk or cut release branches |
| Unfinished work | Stays on feature branches | Stays on feature branches | Merged behind **feature flags** |
| Best for | Versioned products with scheduled releases, multiple supported versions | Web apps with continuous deployment | High-performing teams with strong CI and automated tests |
| Downsides | Complex, long-lived branches, big merges, slow feedback | Less suited to supporting several released versions | Needs discipline, fast CI, feature flags |

Most modern teams use GitHub Flow or trunk-based development; DORA research associates trunk-based development with better delivery performance. Git Flow's own author now recommends simpler flows for continuously delivered software.

## How do release branches and hotfixes work?

**Release branch** (Git Flow style): stabilise a version while development continues.

```bash
git switch -c release/1.5.0 develop
# only bug fixes, version bump, changelog
git switch main
git merge --no-ff release/1.5.0
git tag -a v1.5.0 -m "Release 1.5.0"
git switch develop
git merge --no-ff release/1.5.0          # bring the fixes back
git branch -d release/1.5.0
git push origin main develop v1.5.0
```

**Hotfix**: an urgent fix for what is in production.

```bash
git switch -c hotfix/1.5.1 v1.5.0        # branch from the released tag
git commit -am "fix: null check in payment callback"
git switch main && git merge --no-ff hotfix/1.5.1
git tag -a v1.5.1 -m "Hotfix 1.5.1"
git switch develop && git merge --no-ff hotfix/1.5.1   # do not lose the fix
```

In trunk-based development the rule is **fix on trunk first**, then cherry-pick to the release branch, so the fix cannot be forgotten in the next release:

```bash
git switch release/1.5
git cherry-pick -x <fix-sha-from-main>
git tag -a v1.5.1 -m "Hotfix 1.5.1"
```

## How do you use semantic versioning with Git tags?

**Semantic Versioning**: `MAJOR.MINOR.PATCH`

- **MAJOR**: incompatible API changes (2.0.0)
- **MINOR**: backwards-compatible features (1.5.0)
- **PATCH**: backwards-compatible bug fixes (1.5.1)
- Pre-releases and build metadata: `2.0.0-rc.1`, `1.5.0+build.42`

```bash
git tag -a v1.5.0 -m "Release 1.5.0"     # annotated tags for releases
git push origin v1.5.0
git tag -l "v1.*" --sort=-v:refname      # list newest first, version-aware
git describe --tags                      # e.g. v1.5.0-12-g3f9c2ab (12 commits after v1.5.0)
git log v1.4.0..v1.5.0 --oneline         # what changed in a release
```

Practices: tag the exact commit that was built and released, never move a published tag, sign release tags (`git tag -s`), and automate version bumps and changelogs from Conventional Commits with tools like semantic-release or release-please.

## What makes a good commit message? What are Conventional Commits?

Good commit messages:

- **Subject** of about 50 characters, imperative mood ("Add", not "Added"), no trailing period.
- Blank line, then a **body** wrapped around 72 characters explaining **what and why**, not how (the diff shows how).
- Reference tickets ("Refs: JIRA-123", "Closes #42").
- One logical change per commit; avoid "fix stuff" and "WIP" in shared history.

**Conventional Commits** is a structured format:

```text
<type>(<optional scope>)<optional !>: <description>

[optional body]

[optional footer(s)]
```

```text
feat(cart): allow coupon codes at checkout

Coupons are validated against the pricing service before the
order total is recalculated.

Closes #482
```

| Type | Meaning | Version bump |
|---|---|---|
| `feat` | New feature | MINOR |
| `fix` | Bug fix | PATCH |
| `docs`, `style`, `refactor`, `perf`, `test`, `build`, `ci`, `chore`, `revert` | Other changes | None by default |
| `!` after type/scope, or `BREAKING CHANGE:` footer | Breaking change | MAJOR |

Benefits: readable history, automated changelogs and versioning, enforceable with commitlint in a `commit-msg` hook.

## What should you keep out of a Git repository?

| Keep out | Why | Instead |
|---|---|---|
| Secrets: passwords, API keys, private keys, `.env` | Permanent in history, leaks easily | Secret manager, env vars, commit `.env.example` |
| Build output: `target/`, `build/`, `dist/`, `*.class` | Reproducible, causes noise and conflicts | Build in CI, publish artifacts to a registry |
| Dependencies: `node_modules/`, vendored jars | Huge, reproducible | Package manager + **commit the lock file** |
| IDE/OS files: `.idea/`, `.vscode/` (mostly), `.DS_Store` | Personal | Global ignore via `core.excludesFile` |
| Logs, dumps, local databases | Noise, may contain personal data | Ignore them |
| Large binaries (videos, datasets, installers) | Bloats every clone forever | Git LFS or artifact storage |

Do commit: source, tests, build scripts, lock files (`package-lock.json`, `poetry.lock`), `.gitignore`, `.gitattributes`, `.editorconfig`, CI config, documentation, and shared IDE settings if the team agrees.

## How do you handle large files? What is Git LFS?

Git stores every version of every file in every clone, so large binaries that change often make the repository slow forever, and hosts enforce limits (GitHub rejects files over 100 MB).

**Git LFS** (Large File Storage) replaces large files in Git with small **pointer files**; the real content is stored on an LFS server and downloaded for the commits you check out.

```bash
git lfs install                        # once per machine
git lfs track "*.psd" "*.mp4"          # writes patterns to .gitattributes
git add .gitattributes design.psd
git commit -m "Track design files with LFS"
git lfs ls-files

# move files that are already in history into LFS (rewrites history)
git lfs migrate import --include="*.zip" --everything
```

Considerations: everyone needs LFS installed, hosts have storage and bandwidth quotas, and CI must fetch LFS objects. For build outputs and datasets, an artifact repository or object storage is often better than Git.

## What are Git hooks, and how do you share them with a team?

**Hooks** are scripts Git runs at certain events. Client-side hooks live in `.git/hooks/`, which is **not versioned**.

| Hook | When | Common use |
|---|---|---|
| `pre-commit` | Before a commit is created | Lint, format, scan for secrets, fast tests |
| `prepare-commit-msg` | Before the editor opens | Prefill the ticket ID from the branch name |
| `commit-msg` | After the message is written | Enforce Conventional Commits |
| `pre-push` | Before pushing | Run tests |
| `post-checkout`, `post-merge` | After switching or merging | Install dependencies |
| `pre-receive`, `update`, `post-receive` (server) | On the server during a push | Enforce policies, trigger deploys |

Sharing hooks:

```bash
git config core.hooksPath .githooks     # versioned directory of hooks
chmod +x .githooks/commit-msg
```

```bash
#!/bin/sh
# .githooks/commit-msg: reject messages that are not Conventional Commits
pattern='^(feat|fix|docs|style|refactor|perf|test|build|ci|chore|revert)(\(.+\))?!?: .+'
if ! head -n 1 "$1" | grep -Eq "$pattern"; then
  echo "Commit message must follow Conventional Commits, e.g. 'fix(api): handle null id'" >&2
  exit 1
fi
```

Tools:

- **Husky** (JavaScript projects): `npx husky init` creates `.husky/pre-commit` and a `prepare` script; often combined with **lint-staged** to check only staged files.
- **pre-commit** framework (language-agnostic): hooks defined in `.pre-commit-config.yaml`, installed with `pre-commit install` (and `pre-commit install --hook-type commit-msg`).

Hooks can be skipped with `git commit --no-verify`, so **enforce the same checks in CI** and with server-side rules.

## What are signed commits, and why use them?

Git's author and committer fields are just whatever `user.name` and `user.email` say, so anyone can create a commit that claims to be from you. **Signing** proves who created a commit or tag.

SSH signing (Git 2.34+) is the simplest option:

```bash
git config --global gpg.format ssh
git config --global user.signingkey ~/.ssh/id_ed25519.pub
git config --global commit.gpgsign true
git config --global tag.gpgsign true
```

GPG signing:

```bash
git config --global user.signingkey <GPG-KEY-ID>
git commit -S -m "feat: add audit log"
git tag -s v1.5.0 -m "Release 1.5.0"
```

Verifying:

```bash
git log --show-signature -1
git verify-commit HEAD
git verify-tag v1.5.0
```

Upload the public key to your hosting account to get a "Verified" badge. For local verification of SSH signatures, configure `gpg.ssh.allowedSignersFile`. Branch protection can **require signed commits**.

## What are protected branches, and what rules would you configure?

**Protected branches** (GitHub branch protection rules and rulesets, GitLab protected branches) make the server enforce policies on important branches such as `main` and `release/*`.

Typical rules:

- **Require a pull request** before merging, with at least 1 or 2 approvals.
- Require review from **CODEOWNERS** for the paths they own.
- Dismiss stale approvals when new commits are pushed.
- Require **status checks** (build, tests, lint, security scans) to pass, and the branch to be up to date (or use a **merge queue**).
- **Block force pushes and deletion.**
- Require linear history (squash or rebase merges only) and/or signed commits.
- Restrict who can push or bypass; apply rules to admins too.
- Protect release tags as well (`v*`).

These rules complement local hooks, which developers can bypass.

## What are the trade-offs of a monorepo in Git?

A **monorepo** holds many projects or services in one repository.

| Pros | Cons |
|---|---|
| Atomic changes across services and shared libraries | Repository size and Git performance at scale |
| One place for tooling, CI config and code search | CI must build only what changed |
| Easier refactoring and dependency consistency | Ownership and access control are coarser |

Making it work with Git:

```bash
git clone --filter=blob:none <url>             # partial clone
git sparse-checkout set services/billing libs   # only the directories you need
git maintenance start                          # background repack, commit-graph, prefetch
git config core.fsmonitor true                 # faster status on large trees (macOS/Windows)
```

Also: `CODEOWNERS` per directory, path-filtered CI, and build tools with dependency graphs and caching (Nx, Turborepo, Bazel, Gradle).

## Scenario: you committed to the wrong branch. How do you fix it?

**Case 1: committed on `main` (not pushed), the work should be on a new branch.**

```bash
git branch feature/discounts        # new branch pointing at your commits
git reset --hard origin/main        # move main back (stash any uncommitted work first)
git switch feature/discounts
```

**Case 2: the commit belongs on an existing branch.**

```bash
git log --oneline -3                # note the SHA, e.g. 4f1e2d3
git switch feature/discounts
git cherry-pick 4f1e2d3
git switch main
git reset --hard HEAD~1             # remove it from main (only if not pushed)
```

**Case 3: changes are not committed yet.** Uncommitted changes travel with you: `git switch -c feature/discounts` (or `git stash`, `git switch feature/discounts`, `git stash pop`).

**If it was already pushed** to a shared branch, do not reset: cherry-pick it to the right branch and `git revert` it on the wrong one.

## Scenario: a commit contains two unrelated changes. How do you split it?

**If it is the last commit:**

```bash
git reset HEAD~1                    # uncommit, keep changes unstaged
git add -p                          # stage only the hunks of the first change
git commit -m "refactor: extract PriceCalculator"
git add -A
git commit -m "fix: round VAT to two decimals"
```

**If it is an older commit:** use interactive rebase.

```bash
git rebase -i 4f1e2d3^              # mark 4f1e2d3 as "edit"
git reset HEAD~1                    # when the rebase stops at it
git add -p && git commit -m "first part"
git add -A && git commit -m "second part"
git rebase --continue
```

This rewrites history, so do it before pushing or only on your own branch, then `git push --force-with-lease`.

## Scenario: someone pushed credentials to a shared repository. What is the response?

Treat it as a **security incident**, not a Git problem.

1. **Revoke or rotate the secret immediately.** This is the only step that actually removes the risk; history cleanup comes after.
2. **Check for misuse**: audit logs of the affected service (cloud console, database, payment provider).
3. **Assess exposure**: public or private repository, forks, clones, CI logs, how long it was exposed.
4. **Purge history** if needed (required for public repos, often policy for private ones):

```bash
git clone git@github.com:acme/shop.git && cd shop
git filter-repo --replace-text replacements.txt    # or: --path config/secrets.yml --invert-paths
git remote add origin git@github.com:acme/shop.git
git push origin --force --all && git push origin --force --tags
```

5. **Coordinate**: temporarily allow the force push on protected branches, tell collaborators to re-clone, and ask the hosting provider to purge cached views and pull request refs if needed.
6. **Prevent recurrence**: `.gitignore` for secret files, secret scanning with push protection, a pre-commit scanner (gitleaks, detect-secrets), and secrets loaded from a vault or environment variables.

## How do you handle line endings and file attributes across operating systems?

Windows uses CRLF line endings, macOS and Linux use LF. Without a policy, files flip endings and diffs show every line changed.

Commit a `.gitattributes` file so the rule travels with the repository:

```text
* text=auto eol=lf
*.bat text eol=crlf
*.png binary
*.jar binary
```

```bash
git add --renormalize .             # apply the new rules to files already committed
git commit -m "chore: normalize line endings"
```

`core.autocrlf` (`true` on Windows, `input` on macOS/Linux) is a per-machine fallback, but `.gitattributes` wins and is shared. The same file also configures Git LFS patterns, diff drivers and merge strategies per path.
