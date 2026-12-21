---
date: "2026-02-20 22:43"
title: "Git for Beginners: Init, Commit & Your First Repo"
description: "Git fundamentals for platform engineers: install Git, create a first repository, learn the three states, undo mistakes safely, and keep secrets out."
---

# Git Basics - Your First Repository

<!-- PATHWAY_ROADMAP:START -->
<div class="pathway-pills" markdown>
:material-map-marker-path: <span class="pathway-pills__label">Part of a deep dive and a pathway:</span> [Git Essentials](git_basics.md){: .pathway-pill } [Debugging With Nothing But a Terminal](https://bradpenney.io/pathways/nothing-but-a-terminal){: .pathway-pill }
</div>

??? abstract ":material-map-legend: Consult the map"

    <div class="grid cards two-col" markdown>

    -   :material-source-repository: __Git Essentials__ — step 1 of 3

        ---

        ← *(first step)* · **you are here** · [Git Collaboration](git_collaboration.md) →

        [Start the deep dive →](git_basics.md)

    -   :material-console: __Debugging With Nothing But a Terminal__ — step 16 of 19

        ---

        ← [Multiple AI CLIs, One tmux Session](https://tools.bradpenney.io/efficiency/multiple_ai_clis_tmux/) · **you are here** · [Git Collaboration](https://tools.bradpenney.io/essentials/git/git_collaboration/) →

        [Start the pathway →](https://bradpenney.io/pathways/nothing-but-a-terminal)

    </div>
<!-- PATHWAY_ROADMAP:END -->

Operational scripts without version control drift into `backup.sh`, `backup_v2.sh`, and `backup_FINAL_USE_THIS_ONE.sh`, until someone runs the wrong one in production and an hour goes into working out which version was actually deployed. **Version control ends that.**

The same holds for Bash scripts, Python automation, and infrastructure as code (IaC: Terraform, Ansible, Kubernetes manifests): every change gets an author, a date, a reason, and a way back. This page installs Git, creates a first repository, explains the three states a change moves through, covers the everyday undo and history commands, and closes with the mistakes worth preventing, starting with committed secrets.

## What Git Is (And Why You Need It)

Git is a **distributed version control system**. In plain English: it tracks every change you make to your files, who made it, when, and why. Think of it as an unlimited undo button combined with a time machine for your code.

Under the hood, Git manages these changes as a **Directed Acyclic Graph (DAG)** of commits. Each commit points to its parent(s) and is identified by a hash of its contents, so history is tamper-evident: change an old commit and every later hash changes. Committed work is hard to lose; *uncommitted* work is not, as the undo section below shows. [Trees](https://cs.bradpenney.io/essentials/trees_basics/) on the Computer Science site covers the structure (a commit's file snapshot is a tree; the history is a DAG).

**For platform engineers, Git solves real problems:**

- **No more file versioning chaos**: One file, complete history, no `script_v2_final.sh` sprawl
- **Collaboration without overwriting**: Multiple people can work on the same scripts, and Git flags genuine conflicts instead of silently keeping the last save
- **Audit trail**: Know exactly who changed what configuration and when (critical for compliance and incident response)
- **Safe experimentation**: Try changes in isolation, roll back if they break production
- **Sharing and backup**: Your code lives on remote servers (GitHub, GitLab), not just your laptop

## Quick Start: Your First Repository

The fastest way in is to put one existing script under version control.

### Installation

Git is in every major package manager; this page assumes Git 2.23 or later (for `git restore`), so check with `git --version`.

=== ":material-linux: Linux"

    ```bash title="Install Git on Linux" linenums="1"
    # Debian/Ubuntu
    sudo apt update && sudo apt install git

    # RHEL/Fedora/CentOS
    sudo dnf install git
    ```

=== ":material-apple: macOS"

    ```bash title="Install Git on macOS" linenums="1"
    # Using Homebrew
    brew install git

    # Or use Xcode Command Line Tools
    xcode-select --install
    ```

=== ":material-microsoft-windows: Windows"

    **Choose your approach based on your workflow:**

    === ":material-application-outline: Git for Windows (Recommended)"

        **Best for:** Working primarily on Windows, deploying to Linux servers

        1. Download from [git-scm.com](https://git-scm.com/download/win)
        2. Run the installer with these **critical settings**:

            - **Default editor**: Choose VS Code, Vim, or Nano (NOT Notepad)
            - **PATH environment**: "Git from the command line and also from 3rd-party software"
            - **Line ending conversions**: **"Checkout as-is, commit Unix-style line endings"** (1)
            - **Terminal emulator**: Use MinTTY (Git Bash) or Windows Terminal
            - **Credential helper**: Git Credential Manager (enables GitHub/GitLab auth)

        3. After installation, use **Git Bash** for Unix-like commands or **PowerShell** if you prefer Windows-native tools.

        **Critical post-installation configuration:**

        ```bash title="Configure Line Endings" linenums="1"
        git config --global core.autocrlf input  # (1)!
        ```

        1. Windows uses CRLF (`\r\n`) line endings, Linux and macOS use LF (`\n`); the wrong setting causes spurious diffs and breaks shell scripts deployed to Linux servers. `core.autocrlf input` (the installer's "Checkout as-is, commit Unix-style" option) means: leave files alone when checking out, but convert CRLF to LF when committing. This prevents Windows line endings from breaking scripts on Linux servers. A per-repository `.gitattributes` file with `* text=auto eol=lf` is more robust still, because it travels with the repository and applies to every contributor regardless of their settings.

    === ":material-linux: WSL2 (Linux Subsystem)"

        **Best for:** Managing Linux infrastructure from Windows, need native Linux tools

        ```powershell title="Install WSL2 and Git" linenums="1"
        # In PowerShell (as Administrator)
        wsl --install -d Ubuntu

        # Inside WSL2 Ubuntu terminal
        sudo apt update && sudo apt install git
        ```

        **Why WSL2:**

        - Native Linux Git behavior (no line ending issues)
        - Access to Linux-native tools (`bash`, `ssh`, `grep`, etc.)
        - Same commands as your production Linux servers
        - Can edit files with Windows tools, commit with Linux Git

### Configure Git (One-Time Setup)

Git needs to know who you are so it can attribute changes correctly:

```bash title="Configure Your Identity" linenums="1"
git config --global user.name "Your Name"  # (1)!
git config --global user.email "you@example.com"  # (2)!
```

1. Your name appears in commit history; use your real name for professional work
2. Your email links commits to your GitHub or GitLab account

### Create Your First Repository

With identity set, an existing script goes under version control in four commands:

```bash title="Initialize a Git Repository" linenums="1"
cd ~/scripts  # (1)!
git init -b main  # (2)!
git add backup.sh  # (3)!
git commit -m "Initial commit: backup script v1"  # (4)!
```

1. Navigate to your scripts directory
2. Initialize Git: creates a `.git` folder to track history. `-b main` names the first branch; without it, Git uses `init.defaultBranch` from your config, or `master` with a hint if that's unset (set it once with `git config --global init.defaultBranch main`)
3. Stage the file: tell Git to include it in the next commit
4. Commit: save a snapshot with a descriptive message

![Running git init, git add, and git commit on a real script, showing Git's actual output at each step](../../images/terminal/git_init_commit.gif)

The script is now version controlled, with one commit of history.

## Understanding What Just Happened: The Three States

That took `git add` and then `git commit`: **why two commands** instead of one "save"?

Git moves changes through **three distinct states**, which gives precise control over what gets saved and when. The extra step is what lets related changes be staged together, reviewed before committing, and kept in a clean history.

**What you just did:**

1. `git add backup.sh`: moved the file from **Modified** to **Staged** (marked it for inclusion)
2. `git commit`: moved it from **Staged** to **Committed** (saved in history)

Each state has its own command and its own purpose:

<figure markdown>
![The three states of a change in Git. Modified: changes you made in the working directory. git add moves them to Staged, in the staging area, ready to commit. git commit moves them to Committed, saved in the repository's history. git checkout brings a committed version back into the working directory.](../../images/git_basics/three_states.svg){ width="900" }
<figcaption>Modified, staged, committed: two commands move a change forward.</figcaption>
</figure>

<div class="grid cards" markdown>

-   :material-file-edit: **Modified**

    ---

    **What it means:** You've changed a file but haven't told Git about it yet.

    ```bash title="See Modified Files" linenums="1"
    git status  # Shows modified files in red
    ```

    **In your workflow:** You're editing `deploy.sh` and making changes locally.

-   :material-file-check: **Staged**

    ---

    **What it means:** You've marked changes to be included in the next commit.

    ```bash title="Stage Files" linenums="1"
    git add deploy.sh  # Stage specific file
    git add .  # Stage all changes (use carefully!)
    ```

    **In your workflow:** You've finished editing and you're ready to save a snapshot.

-   :material-lock: **Committed**

    ---

    **What it means:** Changes are saved in Git's history.

    ```bash title="Commit Changes" linenums="1"
    git commit -m "Add error handling to deploy script"
    ```

    **In your workflow:** You can return to this version at any time, as long as a branch or tag still leads to it.

</div>

## Common Scenarios for Platform Engineers

Three situations come up constantly: tracking scripts, undoing mistakes, and reading history.

=== ":material-script-text: Tracking Script Changes"

    You maintain a collection of operational scripts. Version control them properly:

    ```bash title="Version Control Your Scripts" linenums="1"
    cd ~/ops-scripts
    git init

    # Add scripts one at a time (safer than git add .)
    git add backup.sh
    git add deploy.sh
    git add cleanup.sh

    git commit -m "Initial commit: core ops scripts"
    ```

    **Why per-file staging matters:** You might have test files, credentials, or temporary scripts you don't want to commit.

=== ":material-undo: Undoing Mistakes"

    Git has a safe undo for each stage, and one of them deletes work for good:

    ```bash title="Undo Commands" linenums="1"
    # Discard local changes (before staging)
    git restore backup.sh  # (1)!

    # Unstage a file (oops, didn't mean to add that!)
    git restore --staged secret.env  # (2)!

    # Change the last commit message
    git commit --amend -m "Better message"  # (3)!

    # Undo the last commit but keep changes
    git reset --soft HEAD~1  # (4)!
    ```

    1. Throw away local edits and go back to the last committed version. **This is permanent:** changes that were never staged or committed were never stored in Git, so nothing can bring them back (the same goes for `git reset --hard` and `git checkout -- <file>`)
    2. Remove the file from the staging area but keep your local changes
    3. Replace the most recent commit (new message, or more files). Only do this before pushing: it rewrites the commit, and anyone who already pulled it will diverge
    4. Uncommit but keep the changes staged: useful after committing too early, again before pushing

=== ":material-timeline-text: Viewing History"

    Who changed the firewall rules last Tuesday? Git knows:

    ```bash title="Investigate History" linenums="1"
    # See recent commits
    git log  # (1)!

    # See what changed in each commit
    git log -p  # (2)!

    # See who wrote each line of a file
    git blame firewall-rules.sh  # (3)!

    # Search commit messages
    git log --grep="firewall"  # (4)!
    ```

    1. Shows commit history with messages, authors, dates
    2. Shows actual code changes in each commit
    3. Line-by-line attribution, most useful with teammates (more in [Git Collaboration](git_collaboration.md))
    4. Find commits mentioning "firewall", useful during incident investigation

## Avoiding Common Pitfalls

Three habits prevent most early Git trouble. The first matters most, because a committed secret can't be fully undone:

<div class="grid cards" markdown>

-   :material-shield-alert: **Never Commit Secrets**

    ---

    **The problem:** Credentials, API keys, and passwords in Git history are readable by everyone who ever clones the repository.

    **The prevention:** Use `.gitignore` to keep secret files from being tracked, and a secret scanner such as [`gitleaks`](https://github.com/gitleaks/gitleaks) in a pre-commit hook to catch the ones that slip through.

    ```text title="Add to .gitignore" linenums="1"
    # Secrets and credentials
    .env
    *.pem
    *.key
    credentials.json
    config/secrets.yml
    ```

    **Why this matters:** Once committed, a secret stays in history even if the file is deleted later, and `.gitignore` doesn't untrack a file that's already committed (`git rm --cached <file>` stops tracking it). If a secret was committed, **rotate it first**: revoke it and issue a new one, because it must be assumed copied. Rewriting history afterward with [`git filter-repo`](https://github.com/newren/git-filter-repo) removes it from the repository, but not from existing clones, forks, or caches ([GitHub's guide](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository)).

-   :material-message-text: **Write Meaningful Commit Messages**

    ---

    **The problem:** "Fixed stuff" doesn't help anyone, including the author six months later.

    ```text title="Good Commit Message Example"
    feat: add retry logic to backup script

    Added 3 retry attempts with exponential backoff
    when S3 upload fails. Prevents backup failures
    during temporary network issues.

    Resolves ticket OPS-1234
    ```

    **The format:** First line is a summary of about 50 characters, the convention Git's own tools are built around. The body explains *why* the change was made. (The `feat:` prefix follows [Conventional Commits](https://www.conventionalcommits.org/), a convention some teams use.)

-   :material-folder-alert: **Use .gitignore Strategically**

    ---

    **The problem:** Temporary files, logs, and build artifacts don't belong in version control.

    ```text title=".gitignore Example" linenums="1"
    # Python
    __pycache__/
    *.pyc
    .venv/

    # Terraform
    .terraform/
    *.tfstate
    *.tfstate.backup

    # Secrets
    .env
    *.pem
    credentials.json

    # Logs
    *.log
    ```

    **Key insight:** If it's generated, temporary, or secret, it doesn't belong in Git.

</div>

## Quick Reference

The commands from this page, plus the remote basics from the next one, in one block:

```bash title="Essential Git Commands" linenums="1"
# Setup
git config --global user.name "Name"
git config --global user.email "email"

# Start tracking
git init                          # Create new repository
git clone <url>                   # Copy existing repository

# Daily workflow
git status                        # See what's changed
git diff                          # See changes in detail
git add <file>                    # Stage changes
git commit -m "message"           # Save snapshot
git log                           # View history

# Undo mistakes
git restore <file>                # Discard local changes
git restore --staged <file>       # Unstage
git commit --amend                # Fix last commit
git reset --soft HEAD~1           # Undo last commit, keep changes

# Collaboration
git pull origin main              # Get latest changes
git push origin main              # Share your changes
git remote -v                     # See remote repositories
```

## Practice Problems

??? question "Practice Problem 1: Undoing Staged Changes"

    You accidentally ran `git add .` and included a file named `database_password.txt`. The file is now staged. How do you remove it from the staging area WITHOUT deleting the file from your disk?

    ??? tip "Solution"

        ```bash
        git restore --staged database_password.txt
        ```

        This moves the file back out of the staging area. The file remains on disk, but Git won't include it in the next commit. Add it to `.gitignore` straight away so the next `git add .` doesn't pick it up again.

??? question "Practice Problem 2: Viewing History"

    Someone changed the backup script last week and it's been failing ever since. How do you find out who changed it and what they modified?

    ??? tip "Solution"

        ```bash
        # See recent commits for this file
        git log backup.sh

        # See the actual changes
        git log -p backup.sh

        # See line-by-line attribution
        git blame backup.sh
        ```

        `git log` shows who committed what and when. `git log -p` shows the actual code changes. `git blame` shows who wrote each line currently in the file (most useful for team collaboration, covered in [Git Collaboration](git_collaboration.md)).

??? question "Practice Problem 3: Undoing a Committed Change"

    You committed a change to `cleanup.sh`, but it's causing problems. You haven't pushed it yet. How do you undo the commit but keep your file changes so you can fix them?

    ??? tip "Solution"

        ```bash
        git reset --soft HEAD~1
        ```

        This undoes the most recent commit but leaves your changes in the staging area. You can now edit the file, fix the problem, and commit again. Use `--soft` to keep changes staged, or `--mixed` to unstage them (but still keep file changes).

## Key Takeaways

| Concept | What It Means | Why It Matters |
|:--------|:--------------|:---------------|
| **Repository** | A project tracked by Git (the `.git` folder) | Your scripts/configs have complete history |
| **Modified** | Changed files in working directory | Unsaved edits: `git restore` discards them for good |
| **Staged** | Files marked for the next commit | Precise control over what gets saved |
| **Committed** | Saved in Git history | A snapshot you can return to |
| **Committed secret** | Stays in history after deletion | Rotate it first; then rewrite history with `git filter-repo` |
| **Remote** | Repository on GitHub/GitLab/etc | Collaboration and backup |
| **Clone** | Download a repository copy | Get teammates' code with full history |
| **Pull** | Get latest changes from remote | Stay in sync with team |
| **Push** | Send your commits to remote | Share your work with team |

## What's Next

- **[Git Collaboration](git_collaboration.md)** — working with remotes: clone, push, pull, and branching with a team.

## Further Reading

### Official Documentation

- [Pro Git Book](https://git-scm.com/book/en/v2) - The comprehensive Git reference, free online
- [Git Documentation](https://git-scm.com/doc) - Official docs and command reference

### Related Tools & Workflows

- [GitHub Flow](https://docs.github.com/en/get-started/using-github/github-flow) - Simple branch-based workflow for teams
- [Pre-commit Hooks](https://pre-commit.com/) - Automate checks before commits (linting, security scans)

### Platform Engineering Context

- [Terraform Recommended Practices](https://developer.hashicorp.com/terraform/cloud-docs/recommended-practices) - Why version control matters for IaC
- [The Twelve-Factor App](https://12factor.net/) - Modern app/platform engineering principles (includes version control)
