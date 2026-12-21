---
date: "2026-08-05 10:45"
title: "FZF Mastery: The Interactive Glue"
description: "fzf turns any list into an interactive picker: choose a pod, branch, file or process by typing a few letters, then hand the selection to the next command."
---

# FZF Mastery: The Interactive Glue

<!-- PATHWAY_ROADMAP:START -->
<div class="pathway-pills" markdown>
:material-map-marker-path: <span class="pathway-pills__label">Part of a pathway:</span> [Debugging With Nothing But a Terminal](https://bradpenney.io/pathways/nothing-but-a-terminal){: .pathway-pill }
</div>

??? abstract ":material-map-legend: Consult the map"

    <div class="grid cards" markdown>

    -   :material-console: __Debugging With Nothing But a Terminal__ — step 14 of 19

        ---

        ← [tmux](https://tools.bradpenney.io/efficiency/tmux/) · **you are here** · [Multiple AI CLIs, One tmux Session](https://tools.bradpenney.io/efficiency/multiple_ai_clis_tmux/) →

        [Start the pathway →](https://bradpenney.io/pathways/nothing-but-a-terminal)

    </div>
<!-- PATHWAY_ROADMAP:END -->

`fzf` is best known for fuzzy history search on `Ctrl+r`, but that binding is one application of a more general tool: an **interactive filter** that sits in the middle of a pipeline. **Any list goes in, the chosen line comes out.**

`fzf` reads lines on standard input, narrows them as you type, and prints the selection, so it combines with any command that produces a list and any command that acts on one. This page covers installation and shell integration, the one-filter model, safe one-liners, platform scenarios, and the preview, multi-select and key-binding features.

## Installation

Install the binary, then enable its shell integration, which provides the `Ctrl+r` (history), `Ctrl+t` (file) and `Alt+c` (directory) key bindings:

=== ":material-linux: Linux"

    ```bash title="Install fzf on Linux" linenums="1"
    # Debian/Ubuntu
    sudo apt-get update && sudo apt-get install fzf

    # RHEL/CentOS/Fedora
    sudo dnf install fzf
    ```

=== ":material-apple: macOS"

    ```bash title="Install fzf on macOS" linenums="1"
    brew install fzf
    ```

=== ":material-microsoft-windows: Windows"

    ```bash title="Install fzf on Windows" linenums="1"
    choco install fzf
    # or
    scoop install fzf
    ```

Then add one line to the shell's startup file (fzf 0.48 and later):

```bash title="Enable fzf Shell Integration" linenums="1"
eval "$(fzf --bash)"     # in ~/.bashrc
source <(fzf --zsh)      # in ~/.zshrc
```

Older distribution packages lack these flags (Ubuntu 24.04 ships fzf 0.44); `apt show fzf` names the key-bindings script to source instead, under `/usr/share/doc/fzf/examples/`. The examples below also use [`fd`](https://github.com/sharkdp/fd) and [`bat`](https://github.com/sharkdp/bat), which Debian and Ubuntu install as `fdfind` and `batcat`.

## The Core Concept: One Filter, Many Lists

The same primitive sits in front of almost any list you'd otherwise scroll through by hand:

<figure markdown>
![fzf as a hub. Any list on standard input, such as file names, the process list, git branches or pod names, flows into one fuzzy filter: type a few letters and pick. The selection is piped onward to an action: open in editor, kill the selected process, check out the branch, or tail the pod's logs.](../images/fzf_advanced/one_filter.svg){ width="900" }
<figcaption>Any list in, any action out, one filter in the middle.</figcaption>
</figure>

Every alias and scenario below is the same shape: pipe a list in, get one selection out, hand it to the next command.

## Quick Start: The One-Liners

Three shell functions show the pattern. Each does nothing if the picker is canceled with `Esc`:

```bash title="FZF One-Liners" linenums="1"
# Select a file and open it in your editor
fo() { local f; f=$(fd --type f | fzf) && "${EDITOR:-vim}" "$f"; }

# Select a process to stop (SIGTERM, so it can shut down cleanly)
pk() { ps -ef | fzf --header-lines=1 | awk '{print $2}' | xargs -r kill; }  # (1)!

# Select a git branch to switch to
gsw() { git branch --format='%(refname:short)' | fzf | xargs -r git switch; }  # (2)!
```

1. `--header-lines=1` keeps the `ps` column header pinned and unselectable. `xargs -r` runs nothing if nothing was selected. Plain `kill` sends SIGTERM; reach for `kill -9` only when a process ignores it.
2. `--format='%(refname:short)'` lists bare branch names. Plain `git branch` prefixes the current branch with `* `, which would be passed to `git` as an argument.

## Why FZF Matters for Platform Work

Platform work means acting on resources with long, generated names (pods, containers, branches, files) spread across many namespaces. `fzf` replaces copying a name from one command's output into the next with picking it from a list.

### Common Scenarios

The same shape works for clusters, containers and data:

=== ":material-kubernetes: Interactive Pod Logs"

    Pick a pod from the current namespace and follow its logs:

    ```bash title="Interactive Logs" linenums="1"
    kl() {
      local pod
      pod=$(kubectl get pods -o name | fzf --prompt="Pod > ") || return
      kubectl logs -f "$pod"
    }
    ```

=== ":material-docker: Cleaning Up Containers"

    Select several stopped containers and remove them in one go (the command is identical with `podman`):

    ```bash title="Bulk Cleanup" linenums="1"
    dc() {
      docker ps -a --filter status=exited --format '{{.ID}}  {{.Names}}  {{.Status}}' |
        fzf --multi | awk '{print $1}' | xargs -r docker rm
    }
    ```

    Listing only exited containers, and using `docker rm` without `-f`, means a running container can't be removed by a stray `Tab`.

=== ":material-history: Searching JSON with fzf"

    Pick a top-level key from a large JSON file and print its value (requires [`jq`](../essentials/jq_parsing_json.md)):

    ```bash title="JSON Browser" linenums="1"
    jk() {
      local key
      key=$(jq -r 'keys[]' "$1" | fzf --preview "jq --arg k {} '.[\$k]' $1") || return
      jq --arg k "$key" '.[$k]' "$1"
    }
    ```

    `jk config.json` previews each key's value as you move through the list. Passing the key with `--arg` keeps names like `log-level`, which `jq` would read as subtraction in `.log-level`, working.

## Advanced FZF Features

Three flags turn a basic selector into a real interface:

<div class="grid cards" markdown>

-   :material-eye: **The Preview Window**

    ---

    **Why it matters:** It shows the contents of a file or the details of a resource *before* selection, instead of guessing from the name alone.

    ```bash title="Preview Files While Filtering" linenums="1"
    fzf --preview 'bat --color=always {}'
    ```

-   :material-cursor-default-click: **Multi-Select (`-m`)**

    ---

    **Why it matters:** `Tab` marks several items, and `Enter` returns all of them, for bulk operations on a batch of files or services.

    ```bash title="Select Multiple Files, Then Remove Them" linenums="1"
    fzf --multi --print0 | xargs -0 -r rm --
    ```

    `--print0` and `xargs -0` separate the selections with null bytes, so file names containing spaces arrive intact; `--` stops a name starting with `-` being read as an option.

-   :material-keyboard: **Custom Bindings**

    ---

    **Why it matters:** Keys bound inside `fzf` act on the highlighted item without leaving the selector.

    ```bash title="Open a File in Vim Without Leaving fzf" linenums="1"
    fzf --bind 'ctrl-e:execute(vim {})'
    ```

</div>

## Practice Problems

??? question "Practice Problem 1: Previews"

    How would you create an `fzf` command that lists the files under the current directory (its default input, when nothing is piped in) and previews the first 10 lines of each as you move through the list?

    ??? tip "Solution"

        ```bash title="Preview First 10 Lines of Each File" linenums="1"
        fzf --preview 'head -n 10 {}'
        ```

??? question "Practice Problem 2: Extraction"

    When you pipe `ps -ef` into `fzf`, the output contains many columns. How do you extract just the PID (the second column) of the selected line?

    ??? tip "Solution"

        ```bash title="Extract the PID Column from a Selection" linenums="1"
        ps -ef | fzf | awk '{print $2}'
        ```

        `fzf` returns the whole selected line, so `awk` (or `cut`) extracts the field the next command needs.

## Key Takeaways

| Feature | Flag | Purpose |
|:--------|:-----|:--------|
| **Multi-select**| `-m` or `--multi` | Select multiple items with `Tab` |
| **Preview** | `--preview 'cmd'` | Run a command on the current item |
| **Prompt** | `--prompt 'text'` | Change the input prompt |
| **Header** | `--header 'text'` | Add a static header at the top |
| **Exact Match** | `-e` | Use exact matching instead of fuzzy |
| **Header lines** | `--header-lines=N` | Pin the first N input lines (column headers) |
| **Safe hand-off** | `xargs -r`, `--print0` | Do nothing on cancel; keep names with spaces intact |

## What's Next

- **[Multiple AI CLIs, One tmux Session](multiple_ai_clis_tmux.md)** — running several tools side by side in panes and moving answers between them.
- **[GitHub CLI (gh): Workflow Automation](github_cli.md)** — lists of pull requests and workflow runs, ready to pipe into `fzf`.

## Further Reading

### Official Documentation

- [fzf Wiki: Examples](https://github.com/junegunn/fzf/wiki/examples) - Community-built functions for Git, processes, and more.
- [fzf Manual](https://github.com/junegunn/fzf/blob/master/man/man1/fzf.1) - Detailed reference for all flags and bindings.

### Related Tools & Alternatives

- [Skim](https://github.com/lotabout/skim) - A similar fuzzy finder written in Rust.
- [Peco](https://github.com/peco/peco) - Another interactive filtering tool.

### Deep Dives

- [Pipes and Redirection](https://linux.bradpenney.io/essentials/pipes_and_redirection/) - The core Unix philosophy — small tools connected by pipes — that makes `fzf` so powerful as connective tissue.
