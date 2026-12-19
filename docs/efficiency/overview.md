---
date: "2026-08-05 12:00"
title: "Efficiency: Terminal Workflows for Platform Engineers"
description: "Terminal workflows for platform engineers: SSH config and jump hosts, persistent tmux sessions, fuzzy pickers, Git workflows for infrastructure, and gh."
---

# Efficiency: Move Faster in the Terminal

Essentials gets through an incident without leaving the terminal. Efficiency is what those same moves look like with daily practice: SSH that's configured once, sessions that survive a dropped connection, filtering instead of memorizing exact names, a branching workflow for infrastructure changes, and GitHub without a browser tab.

## Who This Is For

Efficiency assumes:

- Daily SSH access to servers and comfort in a shell
- Interest in moves that become muscle memory, not a first introduction
- A colleague-to-colleague tone, with full working context

## What You'll Be Able to Do

Each article starts from a situation:

| Situation | Article |
|:----------|:--------|
| SSH itself has become a bottleneck: too many hosts, too many flags | [SSH Mastery](ssh_mastery.md) |
| Your SSH connection drops mid-task and you need the session to still be there | [Terminal Multiplexing with tmux](tmux.md) |
| You're navigating dozens of pods, branches, or files and don't want to type exact names | [FZF Mastery](fzf_advanced.md) |
| One AI CLI gave you an answer and you want a second opinion before you act on it | [Multiple AI CLIs, One tmux Session](multiple_ai_clis_tmux.md) |
| Two people are touching the same infrastructure file on different branches | [Git Workflows for Infrastructure](git_workflows.md) |
| You want PRs, CI status, and reviews without leaving the shell | [GitHub CLI](github_cli.md) |

## The Articles

In suggested reading order:

1. **[SSH Mastery](ssh_mastery.md)** — `~/.ssh/config` aliases, jump hosts via `ProxyJump`, and local port forwarding
2. **[Terminal Multiplexing with tmux](tmux.md)** — sessions that outlive a dropped connection
3. **[FZF Mastery](fzf_advanced.md)** — one filtering primitive wired into file, process, and branch selection
4. **[Multiple AI CLIs, One tmux Session](multiple_ai_clis_tmux.md)** — splitting panes across more than one AI CLI to cross-check an answer
5. **[Git Workflows for Infrastructure](git_workflows.md)** — the feature-branch workflow built for IaC, and re-validating YAML after a merge conflict
6. **[GitHub CLI](github_cli.md)** — PRs, CI runs, and reviews from the shell, with `gh api` piping straight into `jq`

Shell productivity, `direnv`, and remote editing will join this tier.

---

Start with **[SSH Mastery](ssh_mastery.md)** if you're still typing full connection strings, or jump straight to **[Terminal Multiplexing with tmux](tmux.md)** if a dropped session just cost you work.

After Efficiency, the **Mastery** tier *(in progress)* will cover turning manual work into automation: Git internals, Makefiles and pre-commit hooks, and CI-driven operations.
