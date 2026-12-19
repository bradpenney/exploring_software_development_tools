---
date: "2026-02-20 22:43"
title: "Git Clone, Push & Pull: Remote Collaboration Guide"
description: "Collaborating with Git: clone repositories, branch, push and pull safely, resolve conflicts, and keep secrets and force-pushes away from shared history."
---

# Git Collaboration - Working with Remote Repositories

<!-- PATHWAY_ROADMAP:START -->
<div class="pathway-pills" markdown>
:material-map-marker-path: <span class="pathway-pills__label">Part of a deep dive and a pathway:</span> [Git Essentials](git_basics.md){: .pathway-pill } [Debugging With Nothing But a Terminal](https://bradpenney.io/pathways/nothing-but-a-terminal){: .pathway-pill }
</div>

??? abstract ":material-map-legend: Consult the map"

    <div class="grid cards two-col" markdown>

    -   :material-source-repository: __Git Essentials__ — step 2 of 3

        ---

        ← [Git Basics](git_basics.md) · **you are here** · [Git Workflows for Infrastructure](../../efficiency/git_workflows.md) →

        [Start the deep dive →](git_basics.md)

    -   :material-console: __Debugging With Nothing But a Terminal__ — step 17 of 20

        ---

        ← [Git Basics](https://tools.bradpenney.io/essentials/git/git_basics/) · **you are here** · [Git Workflows for Infrastructure](https://tools.bradpenney.io/efficiency/git_workflows/) →

        [Start the pathway →](https://bradpenney.io/pathways/nothing-but-a-terminal)

    </div>
<!-- PATHWAY_ROADMAP:END -->

On a platform team, the first request is often a repository link and a task: "Clone the monitoring scripts repo and add a disk space check." That raises three practical questions: where the code goes, how to work on it without disturbing anyone, and how changes get back to the team.

Team scripts and infrastructure code live on shared hosts (GitHub, GitLab, Bitbucket), not on one laptop. This page builds on [Git Basics](git_basics.md): it explains remote repositories, the clone/pull/push cycle, a branch-based daily workflow, and how to recover when a pull conflicts or a push goes wrong.

## What Are Remote Repositories?

A **remote repository** is a copy of the project hosted on a server (GitHub, GitLab, an internal Git server) that the team treats as the shared source of truth.

**Why remote repositories matter for platform engineers:**

- **Collaboration:** multiple people can work on the same scripts and infrastructure code
- **Backup:** the code exists on a server, not just one laptop
- **Code review:** teammates can review changes before they reach production
- **CI/CD (continuous integration and delivery):** automated testing and deployment on every push
- **Audit trail:** complete history of who changed what and when

**The workflow:**

<figure markdown>
![The remote loop. A remote repository on GitHub or GitLab is the shared copy. git clone, once, and git pull, daily, bring it down to your local copy; git add and git commit turn your edits into local commits; git push sends them back up to the remote.](../../images/git_collaboration/remote_loop.svg){ width="900" }
<figcaption>Clone once; after that, pull brings work down and push sends yours up.</figcaption>
</figure>

## Getting Started: Two Common Scenarios

Platform engineers encounter two main scenarios with remote repositories:

=== ":material-download: Joining an Existing Project"

    **The situation:** Your team already has a repository with scripts/configs. You need to get the code and start contributing.

    **What you do:** Clone the repository to get a local copy.

    ```bash title="Clone an Existing Repository" linenums="1"
    git clone git@github.com:company/ops-scripts.git  # (1)!
    cd ops-scripts  # (2)!
    ls -la  # (3)!
    ```

    1. Downloads the entire repository including all history
    2. Navigate into the cloned directory
    3. See all the files: a complete working copy

    **Key insight:** `clone` creates a new directory with the repository name. You get everything: files, history, branches.

=== ":material-upload: Sharing Your Own Scripts"

    **The situation:** You've been working on scripts locally (using Git Basics). Now you want to share them with your team.

    **What you do:** Create a remote repository and push your local work to it.

    ```bash title="Push Local Repository to Remote" linenums="1"
    # (After creating repo on GitHub/GitLab)
    git remote add origin git@github.com:you/monitoring-scripts.git  # (1)!
    git branch -M main  # (2)!
    git push -u origin main  # (3)!
    ```

    1. Link your local repo to the remote repository
    2. Ensure your branch is named "main" (modern convention)
    3. Push your code and set upstream tracking (initial push only; see the warning below)

    !!! warning "After This Initial Push"

        Pushing straight to `main` is only for this one-time setup of a new repository. Once teammates join, **always work on branches** and merge to `main` through pull requests (see the Daily Collaboration Workflow section below).

## Understanding Clone, Pull, and Push

Three commands control collaboration:

| Command | Direction | What It Does | When You Use It |
|:--------|:---------:|:-------------|:----------------|
| **`git clone`** | Remote → Local | Downloads entire repository for first time | Joining a new project |
| **`git pull`** | Remote → Local | Updates your local copy with team's changes | Morning sync, before starting work |
| **`git push`** | Local → Remote | Sends your commits to the remote | Sharing your completed work |

## Setting Up Remote Repositories

The exact steps depend on where your team hosts its Git server — the underlying `git remote add` and `git push -u` commands are the same everywhere, only the web UI for creating the repository changes.

=== ":material-github: GitHub"

    **Step 1: Create repository on GitHub**

    1. Go to [github.com](https://github.com) and click "New repository"
    2. Name it (e.g., `ops-scripts`)
    3. Choose public or private
    4. **Don't** initialize with README (you already have local commits)
    5. Click "Create repository"

    **Step 2: Link your local repository**

    ```bash title="Connect to GitHub" linenums="1"
    git remote add origin git@github.com:username/ops-scripts.git
    git push -u origin main
    ```

    **SSH vs HTTPS:** SSH URLs (`git@github.com:...`) authenticate with an SSH key. HTTPS URLs authenticate with a personal access token (GitHub no longer accepts account passwords for Git), which a [credential helper](https://docs.github.com/en/get-started/git-basics/caching-your-github-credentials-in-git) stores so it isn't requested on every push.

=== ":material-gitlab: GitLab"

    **Step 1: Create project on GitLab**

    1. Go to [gitlab.com](https://gitlab.com) and click "New project"
    2. Choose "Create blank project"
    3. Name it and set visibility (public/private)
    4. **Uncheck** "Initialize repository with a README"
    5. Click "Create project"

    **Step 2: Link your local repository**

    ```bash title="Connect to GitLab" linenums="1"
    git remote add origin git@gitlab.com:username/ops-scripts.git
    git push -u origin main
    ```

=== ":material-server: Company Git Server"

    **Your company likely has:**

    - GitHub Enterprise (self-hosted GitHub)
    - Self-hosted GitLab
    - Bitbucket Data Center
    - Azure DevOps Repos

    **The process is the same:**

    ```bash title="Connect to Company Git Server" linenums="1"
    # GitHub Enterprise
    git remote add origin git@github.company.com:team/ops-scripts.git

    # Or other company Git server
    git remote add origin git@git.company.com:team/ops-scripts.git

    git push -u origin main
    ```

    **Ask your team:** What's the Git server URL? Do you need VPN access? Are there naming conventions?

## Daily Collaboration Workflow

Team collaboration with Git follows a rhythm: **sync main, create branch, work, commit, push branch**, then review and merge:

<figure markdown>
![The daily collaboration cycle in seven steps around a loop: 1, sync main with git pull origin main; 2, create your branch with git checkout -b feature/name; 3, work and commit with git add and git commit; 4, push your branch with git push origin feature/name; 5, open a pull request on GitHub or GitLab; 6, code review by teammates; 7, merge to main once approved. Then sync main again and start the next change.](../../images/git_collaboration/daily_cycle.svg){ width="900" }
<figcaption>Seven steps per change, and every change starts from a fresh main.</figcaption>
</figure>

!!! warning "Never Commit Directly to Main"

    On a shared repository, all changes reach `main` through pull requests, and **branch protection** enforces it: a repository setting (on [GitHub](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches) and GitLab alike) that rejects direct pushes and can require reviews and passing checks. It isn't on by default; someone has to configure it.

### Morning: Start with a Clean Sync

Before you touch any code, get the latest changes from your team and create a branch for your work.

```bash title="Morning: Sync and Create Branch" linenums="1"
cd ~/ops-scripts
git checkout main  # (1)!
git pull origin main  # (2)!
git checkout -b feature/disk-monitoring  # (3)!
```

1. Switch to main branch
2. Get latest changes from the team
3. Create a new branch for your work (branch names often use `feature/`, `fix/`, or `chore/` prefixes)

![Running git checkout -b to create a new branch, then git branch to confirm which branch is active](../../images/terminal/git_branch.gif)

**What happens:** `git pull` is `git fetch` (download new commits) followed by integrating them into the current branch. When local `main` has no commits of its own, which is the point of never committing to it, the integration is a **fast-forward**: Git just moves the branch pointer ahead. A typical pull looks like this (Git 2.56):

```text
From github.com:company/ops-scripts
 * branch            main       -> FETCH_HEAD
   1fd1012..cc4c2e5  main       -> origin/main
Updating 1fd1012..cc4c2e5
Fast-forward
 backup.sh | 10 +++++-----
 1 file changed, 5 insertions(+), 5 deletions(-)
```

A teammate changed five lines of `backup.sh` (five lines removed, five added).

If local and remote *both* have new commits, the branches have diverged, and current Git refuses to guess: it stops with "You have divergent branches and need to specify how to reconcile them." The choice is a setting, made once: `git config --global pull.ff only` refuses anything but a fast-forward (the safe default for `main`), `pull.rebase true` replays local commits on top of the remote ones, and `pull.rebase false` creates a merge commit.

### During the Day: Work on Your Branch

On a branch of its own (`feature/disk-monitoring`), work can be committed freely without affecting the team's `main` branch.

```bash title="During the Day: Make Changes" linenums="1"
# Verify you're on your branch
git branch  # (1)!

# Work on your script
vim disk_monitor.sh

# Review, stage, and commit (same workflow as Git Basics)
git status  # (2)!
git diff disk_monitor.sh
git add disk_monitor.sh
git commit -m "Add disk space monitoring with 80% threshold alert"
```

1. Shows which branch you're on (should show `* feature/disk-monitoring`)
2. Use the same review workflow from [Git Basics](git_basics.md): status, diff, add, commit

**Tip for teams:** Commit more frequently than you would solo. Small, focused commits ("Add monitoring function" → "Add threshold logic" → "Add alerts") are easier for teammates to review than one giant "Add disk monitoring" commit.

### End of Day: Push Your Branch

When you're ready to share your work, push your branch to the remote repository. Your teammates can then review it via a pull request before it gets merged to `main`.

```bash title="End of Day: Push Your Branch" linenums="1"
git push -u origin feature/disk-monitoring  # (1)!
```

1. Pushes your branch to the remote repository; `-u` sets up tracking so future pushes can use just `git push`

**What happens next:** After pushing your branch:

1. Open a pull request on GitHub/GitLab/etc.
2. Teammates review your code
3. Once approved, the PR gets merged to `main`
4. You delete your branch and start a new one for the next task

Pushing the branch is the first step toward getting code into `main`; [the GitHub CLI page](../../efficiency/github_cli.md) covers opening and reviewing pull requests from the terminal.

### The Complete Daily Rhythm

The full workflow fits on one screen:

```bash title="Full Daily Git Workflow (Branch-Based)" linenums="1"
# Morning: Sync main and create your branch
git checkout main
git pull origin main
git checkout -b feature/my-feature

# During the day: Work and commit (repeat as needed)
vim script.sh
git add script.sh
git commit -m "Clear description of what changed"

# Before lunch/breaks: Push your branch (backup your work)
git push -u origin feature/my-feature

# End of day: Push your branch
git push origin feature/my-feature
# Then open a pull request on GitHub/GitLab
```

**Key habits:**

- **Always work on a branch:** `main` changes only through pull requests
- **Sync main before creating a branch:** start with the latest code
- **Commit often:** small, focused commits are easier to review
- **Push your branch regularly:** it backs up work to the remote
- **Write clear commit messages:** reviewers read them first

## Common Collaboration Patterns

Beyond the daily rhythm above, four situations come up often enough that the exact commands are worth having ready instead of reconstructing them mid-incident:

=== ":material-clock-outline: The Morning Sync"

    **Start every day with `git pull`:**

    ```bash title="Daily Standup Routine" linenums="1"
    cd ~/infrastructure-repo
    git pull origin main
    # Now you have the latest changes from overnight/other time zones
    ```

    **Why this matters:** It prevents working on outdated code, and shows straight away whether teammates changed files you're about to edit.

=== ":material-account-multiple: Checking Who Changed What"

    **Someone broke the deployment script. Who was it?** Use the `git log` and `git blame` commands from [Git Basics](git_basics.md), but now for team investigation:

    ```bash title="Investigate Team Changes" linenums="1"
    git log --oneline -5           # Last 5 commits from anyone on the team
    git log --author="jane"        # Filter by teammate
    git blame deploy.sh            # Who wrote each line currently in the file
    ```

=== ":material-sync: Checking Remote Status"

    **Am I ahead or behind the team?**

    ```bash title="Check Sync Status" linenums="1"
    git fetch origin  # (1)!
    git status  # (2)!
    ```

    1. Updates remote tracking info (doesn't change your files)
    2. Shows if you're ahead/behind/diverged from origin/main

    **Example output:**

    ```text
    Your branch is ahead of 'origin/main' by 2 commits.
      (use "git push" to publish your local commits)
    ```

=== ":material-download-outline: Getting Specific Versions"

    **Need the version from last week for rollback?**

    ```bash title="View and Checkout Old Versions" linenums="1"
    git log --oneline  # (1)!
    git restore --source=abc1234 deploy.sh  # (2)!
    git diff deploy.sh  # (3)!
    ```

    1. Find the commit hash from last week
    2. Replace the working copy of `deploy.sh` with that commit's version (overwriting any uncommitted edits to it); `git checkout abc1234 -- deploy.sh` is the older equivalent, which also stages it
    3. See what differs between that version and the current commit; commit it to make the rollback official

## Understanding Remote Tracking

When you clone or push with `-u`, Git sets up **remote tracking**:

```bash title="See Remote Configuration" linenums="1"
git remote -v  # (1)!
# origin  git@github.com:company/ops-scripts.git (fetch)
# origin  git@github.com:company/ops-scripts.git (push)

git branch -vv  # (2)!
# * main abc1234 [origin/main] Add monitoring script
```

1. Shows all remote repositories linked to your local repo
2. Shows which remote branch your local branch tracks

**What `-u` does in `git push -u origin main`:**

- Sets `origin/main` as the "upstream" for your local `main` branch
- After this, you can use just `git push` instead of `git push origin main`
- Git knows where to push and pull from automatically

## Avoiding Common Mistakes

Three habits prevent most "why is my push rejected" and "how do I undo this" moments once a team is involved:

<div class="grid cards" markdown>

-   :material-alert: **Don't Push Broken Code**

    ---

    **The problem:** Pushing code that doesn't work wastes reviewers' time and CI runs.

    **The solution:** Test locally before pushing, and let CI repeat the checks on every push.

    ```bash title="Pre-Push Checklist" linenums="1"
    # Run your script locally
    ./monitoring.sh

    # Check syntax if it's code
    python3 -m py_compile script.py  # Python
    bash -n script.sh  # Bash
    shellcheck script.sh  # Bash, deeper

    # Then push the branch
    git push
    ```

-   :material-lock-alert: **Don't Push Secrets**

    ---

    **Setup:** [Git Basics covers `.gitignore`](git_basics.md#avoiding-common-pitfalls); set it up before the first push. Note that `.gitignore` doesn't untrack a file that's already committed.

    **Pre-push check:** review what's leaving, and let a scanner look for credentials:

    ```bash title="Pre-Push Secret Check" linenums="1"
    git diff origin/main...HEAD   # What am I about to push?
    gitleaks git --log-opts="origin/main..HEAD"   # Scan those commits for secrets
    ```

    A dedicated scanner such as [`gitleaks`](https://github.com/gitleaks/gitleaks) (or TruffleHog) knows hundreds of credential formats that a `grep` for "password" misses; run it automatically from a [pre-commit](https://pre-commit.com/) hook so nobody has to remember.

    **If you pushed a secret:** rotate the credential immediately. Once in remote history, deleting it doesn't help: anyone may already have pulled it.

-   :material-arrow-u-down-left: **Integrate Before Pushing**

    ---

    **The problem:** If the remote branch has commits the local one doesn't (a teammate pushed to it, or the branch was pushed from another machine), Git rejects the push rather than discard them.

    **Error you'll see:**

    ```text
    ! [rejected]        feature/disk-monitoring -> feature/disk-monitoring (fetch first)
    error: failed to push some refs
    ```

    **The fix:**

    ```bash title="Integrate, Then Push" linenums="1"
    git pull --rebase   # Replay your commits on top of the remote ones
    # Resolve any conflicts if needed
    git push            # Now the push is a fast-forward
    ```

    After rebasing a branch that was *already pushed*, its history differs from the remote copy, and the push needs `git push --force-with-lease`: unlike `--force`, it refuses if the remote branch moved since you last fetched, so it can't overwrite a teammate's work. Never force-push `main`.

</div>

## When Things Go Wrong

**Scenario: "I pulled and now there are conflicts"**

The pull stops with:

```text
Auto-merging monitoring.sh
CONFLICT (content): Merge conflict in monitoring.sh
Automatic merge failed; fix conflicts and then commit the result.
```

**What this means:** both sides changed the same or adjacent lines of the same file since they diverged, so Git can't tell which version to keep. Changes to different parts of a file, or to different files, merge automatically.

**Resolution:**

1. Open the file: Git marks each conflict with `<<<<<<<`, `=======`, `>>>>>>>`
2. Edit to keep the correct version (yours, theirs, or a combination)
3. Remove the conflict markers
4. `git add monitoring.sh`
5. `git commit` (Git pre-fills a merge message), or `git rebase --continue` if the pull was a rebase
6. `git push`

[Git Workflows for Infrastructure](../../efficiency/git_workflows.md) covers the extra validation a conflict in YAML or other configuration needs before it's safe to merge.

**Scenario: "I pushed and realized I made a mistake"**

Both safe options add a commit instead of rewriting history, so nothing breaks for teammates who already pulled.

**Option 1: Fix it with a new commit** (usual choice)

```bash title="Fix Forward"
vim monitoring.sh
git add monitoring.sh
git commit -m "Fix threshold logic in monitoring script"
git push
```

**Option 2: Revert the commit** (creates an inverse commit)

```bash title="Revert"
git log --oneline  # Find the bad commit hash
git revert abc1234  # Creates a new commit that undoes it
git push
```

**Don't rewrite pushed shared history** with `git push --force`: it replaces the remote branch with yours and silently drops anyone else's commits. On your own feature branch, after a rebase, use `git push --force-with-lease`, which refuses if the remote moved unexpectedly.

## Quick Reference

The commands from this page in one block:

```bash title="Essential Collaboration Commands" linenums="1"
# Getting started
git clone <url>                   # Get a repository for first time
git remote -v                     # See remote repositories

# Daily workflow (branch-based)
git checkout main                 # Switch to main
git pull origin main              # Get latest from team
git checkout -b feature/my-work   # Create your branch
git push -u origin feature/my-work # Push your branch
git fetch origin                  # Update remote info only

# Checking status
git status                        # Am I ahead/behind?
git branch                        # Which branch am I on?
git log origin/main..HEAD         # What haven't I pushed?

# Setting up remotes (initial setup only)
git remote add origin <url>       # Link to remote repository
git push -u origin main           # Initial push (then switch to branches)
```

## Practice Problems

??? question "Practice Problem 1: Cloning and Exploring"

    You're joining a new team. They gave you the repository URL: `git@github.com:company/ansible-playbooks.git`

    Tasks:

    1. Clone the repository
    2. List all files
    3. See the last 5 commits
    4. Find out who last modified `webserver.yml`

    ??? tip "Solution"

        ```bash title="Clone and Explore Repository" linenums="1"
        # Clone the repo
        git clone git@github.com:company/ansible-playbooks.git
        cd ansible-playbooks

        # List all files
        ls -la

        # See last 5 commits
        git log --oneline -5

        # Find who last modified webserver.yml
        git log -1 webserver.yml
        # Or see line-by-line attribution:
        git blame webserver.yml
        ```

??? question "Practice Problem 2: Daily Workflow"

    You're working on a script called `backup.sh`. Your teammate just told you they pushed changes to `main` this morning.

    Tasks:

    1. Sync main with the latest changes
    2. Create a branch for your work
    3. Make your changes to the file
    4. Commit and push your branch

    ??? tip "Solution"

        ```bash title="Branch-Based Workflow" linenums="1"
        # Sync main with teammate's changes
        git checkout main
        git pull origin main

        # Create your branch
        git checkout -b fix/backup-error-handling

        # Make your changes
        vim backup.sh

        # Check what you changed
        git status
        git diff backup.sh

        # Commit your changes to your branch
        git add backup.sh
        git commit -m "Add error handling for S3 upload failures"

        # Push your branch
        git push -u origin fix/backup-error-handling
        # Next: Open a pull request to merge to main
        ```

??? question "Practice Problem 3: Checking Remote Status"

    You've made 3 local commits but haven't pushed yet. You want to know:

    1. Are you ahead or behind the remote?
    2. What commits haven't been pushed yet?

    ??? tip "Solution"

        ```bash title="Check Remote Status" linenums="1"
        # Update remote tracking information
        git fetch origin

        # Check status
        git status
        # Output: "Your branch is ahead of 'origin/main' by 3 commits"

        # See which commits haven't been pushed
        git log origin/main..HEAD
        # Shows your 3 local commits that aren't on the remote yet
        ```

## Key Takeaways

| Concept | Command | When to Use |
|:--------|:--------|:------------|
| **Clone** | `git clone <url>` | First time getting a repository |
| **Branch** | `git checkout -b feature/name` | Create branch for your work |
| **Pull** | `git pull origin main` | Sync main with team's latest changes |
| **Push** | `git push origin feature/name` | Share your branch with team |
| **Remote** | `git remote -v` | See configured remote repositories |
| **Fetch** | `git fetch origin` | Update remote tracking (doesn't change files) |
| **Divergent pull** | `pull.ff only` / `pull.rebase true` | Decide once how `git pull` integrates |
| **Safe force-push** | `git push --force-with-lease` | Only on your own branch, after a rebase |
| **Status** | `git status` | Check if ahead/behind remote |

## What's Next

- **[Git Workflows for Infrastructure](../../efficiency/git_workflows.md)** — the feature-branch discipline these commands build toward, including the extra validation a YAML merge conflict needs that code doesn't.

## Further Reading

### Official Documentation

- [Pro Git: Working with Remotes](https://git-scm.com/book/en/v2/Git-Basics-Working-with-Remotes) - Comprehensive guide to remote repositories
- [GitHub Docs: Getting Started](https://docs.github.com/en/get-started) - GitHub-specific workflows

### Platform-Specific Guides

- [GitHub Flow](https://docs.github.com/en/get-started/using-github/github-flow) - Simple branch-based workflow
- [GitLab: Branching strategies](https://docs.gitlab.com/user/project/repository/branches/strategies/) - GitLab's guide to branch workflows
- [Atlassian Git Tutorials](https://www.atlassian.com/git/tutorials/syncing) - Excellent collaboration guides

### Team Collaboration

- [Code Review Best Practices](https://google.github.io/eng-practices/review/) - Google's code review guide

### Troubleshooting

- [Oh Shit, Git!?!](https://ohshitgit.com/) - Common Git mistakes and how to fix them
- [Git Flight Rules](https://github.com/k88hudson/git-flight-rules) - What to do when things go wrong
