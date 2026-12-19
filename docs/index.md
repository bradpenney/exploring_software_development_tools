---
date: "2025-06-17 22:57"
title: Remove Tool Friction
description: "Practical guides to Git, jq, yq, SSH, tmux, fzf and the GitHub CLI for SREs and platform engineers: less fighting the tools, faster incident work."
---

# Exploring Software Development Tools

**Remove tool friction. Work faster. Keep platforms running.**

<img src="images/exploring_software_development_tools.png" alt="Exploring Software Development Tools" class="img-responsive-right" width="300">

Practical guides for site reliability engineers (SREs) and platform engineers to the terminal tools that infrastructure work runs on.

## The Problem

During an incident, time lost to tools is time not spent on the problem: scrolling raw JSON for one field, losing a half-finished session when SSH drops, retyping the same long commands, or stalling in an unfamiliar editor on a remote server.

**This is tool friction. This site exists to remove it.**

## The Solution

While [Exploring Linux](https://linux.bradpenney.io), [Exploring Python](https://python.bradpenney.io), and [Exploring Kubernetes](https://k8s.bradpenney.io) teach *what* to do, this site teaches the tools that make doing it fast. The articles cover how to:

- Debug incidents with the right diagnostic commands, in the right order
- Keep work alive through dropped SSH connections
- Filter JSON and edit YAML with `jq` and `yq` instead of by eye
- Edit configuration on a remote server with whatever editor is there
- Work with Git, pull requests and CI from the terminal

## How It's Organized

Content is organized by **urgency and job context**:

<div class="grid cards" markdown>

-   :material-package-variant: **[📦 Essentials](essentials/overview.md)**

    ---

    The tools the job runs on daily: Git past "commit and push," inspecting real HTTP traffic, filtering JSON and YAML with [`jq`](essentials/jq_parsing_json.md) and [`yq`](essentials/yq_wrangling_yaml.md), [regex for SREs](essentials/regex_for_sres.md), [terminal diagnostics](essentials/terminal_diagnostics.md), and [Vim survival mode](essentials/vim_survival_mode.md).

-   :material-lightning-bolt: **[⚡ Efficiency](efficiency/overview.md)**

    ---

    Workflows that become muscle memory with daily use:

    - [SSH Mastery](efficiency/ssh_mastery.md) - Config aliases, jump hosts, tunneling
    - [Terminal Multiplexing (`tmux`)](efficiency/tmux.md) - Persistent SSH sessions
    - [FZF Mastery](efficiency/fzf_advanced.md) - Filter anything without memorizing names
    - [Multiple AI CLIs, One tmux Session](efficiency/multiple_ai_clis_tmux.md) - Cross-examining more than one model
    - [Git Workflows](efficiency/git_workflows.md) - Branches and conflict resolution
    - [GitHub CLI (`gh`)](efficiency/github_cli.md) - PRs and CI without leaving the shell

-   :material-target: **🎯 Mastery** *(in progress)*

    ---

    Optional power tools. It will cover a full Neovim setup for remote work, advanced shell functions, automation with Makefiles and pre-commit hooks, and GitHub Actions for infrastructure CI/CD.

</div>

## Deep Dives

A Deep Dive follows one topic from its first article to its last without leaving this site:

<div class="grid cards" markdown>

-   :material-map-marker-path: **[Deep Dives](https://bradpenney.io/deep-dives#dev-tools)**

    ---

    Git Essentials, in order: your first repository, then remote collaboration, then the feature-branch workflow infrastructure teams use. The list lives on bradpenney.io, and every step is an article on this site.

</div>

## Who This Is For

The articles are written for **SREs and platform engineers** whose work:

- Responds to incidents (on-call rotations, debugging under pressure)
- Manages infrastructure as code (Terraform, Ansible, K8s manifests)
- Happens mostly in terminal environments (SSH, remote servers)
- Involves JSON and YAML constantly (APIs, `kubectl` output, logs)
- Includes repetitive tasks worth automating

No traditional developer background is assumed.

## Part of the BradPenney.io Network

This site is part of a family of progressive technical learning resources:

- [Exploring Linux](https://linux.bradpenney.io) — the commands and system these tools run on
- [Exploring Networking](https://networking.bradpenney.io) — what to send with `curl` and how to read the response
- [Exploring Kubernetes](https://k8s.bradpenney.io) — the platform whose JSON and YAML `jq` and `yq` spend their time on
- [Exploring Python](https://python.bradpenney.io) — automation for what outgrows a shell one-liner
- [Exploring Computer Science](https://cs.bradpenney.io) — the ideas underneath: parsers, regular expressions, the HTTP request lifecycle

---

Start with [Essentials](essentials/overview.md) for Git, data wrangling and incident diagnostics, or go to [Efficiency](efficiency/overview.md) once those are solid.

## Subscribe by RSS

New articles publish straight to the [RSS feed](https://tools.bradpenney.io/feed_rss_created.xml) — no algorithm, no email required.

<a href="https://iheartrss.com/"><img src="https://iheartrss.com/iheartrss-dark.svg" alt="I ♥ RSS" width="88" height="31"></a>
