---
date: "2026-08-05 10:30"
title: "Terminal Multiplexing with tmux"
description: "tmux keeps a session alive on the server when the connection breaks: sessions, windows and panes for risky operations, incident layouts, and shared debugging."
---

# Terminal Multiplexing with tmux

<!-- PATHWAY_ROADMAP:START -->
<div class="pathway-pills" markdown>
:material-map-marker-path: <span class="pathway-pills__label">Part of a pathway:</span> [Debugging With Nothing But a Terminal](https://bradpenney.io/pathways/nothing-but-a-terminal){: .pathway-pill }
</div>

??? abstract ":material-map-legend: Consult the map"

    <div class="grid cards" markdown>

    -   :material-console: __Debugging With Nothing But a Terminal__ — step 13 of 20

        ---

        ← [Vim Survival Mode](https://tools.bradpenney.io/essentials/vim_survival_mode/) · **you are here** · [FZF Mastery](https://tools.bradpenney.io/efficiency/fzf_advanced/) →

        [Start the pathway →](https://bradpenney.io/pathways/nothing-but-a-terminal)

    </div>
<!-- PATHWAY_ROADMAP:END -->

When an SSH connection drops during a long-running database migration, the shell it was running in usually goes with it, and the migration may be killed partway through. Inside `tmux`, the migration keeps running, and reconnecting picks up the same terminal mid-command. **That's why risky operations belong inside a multiplexer.**

`tmux` (terminal multiplexer) runs terminal sessions inside a server process on the remote machine, so they survive the connection that started them, and divides one terminal into windows and panes. This page covers installation, the three commands that matter most, how sessions, windows and panes nest, the prefix-key shortcuts, and three working scenarios.

## Installation

`tmux` is packaged everywhere; install it on the servers you connect to, since that's where sessions need to survive:

=== ":material-linux: Linux"

    ```bash title="Install tmux on Linux" linenums="1"
    # Debian/Ubuntu
    sudo apt-get update && sudo apt-get install tmux

    # RHEL/CentOS/Fedora
    sudo dnf install tmux
    ```

=== ":material-apple: macOS"

    ```bash title="Install tmux on macOS" linenums="1"
    brew install tmux
    ```

=== ":material-microsoft-windows: Windows"

    `tmux` is a Unix tool with no native Windows build. Use it inside WSL:

    ```bash title="Install tmux inside WSL" linenums="1"
    sudo apt-get update && sudo apt-get install tmux
    ```

## Quick Start: The 3-Command Survival Guide

Three commands deliver most of the value:

1.  **Start a session**: `tmux new -s my-work`
2.  **Detach (Leave it running)**: Press `Ctrl+b` then `d`
3.  **Attach (Get back to it)**: `tmux attach -t my-work`

## How Tmux Works

`tmux` sits between the terminal emulator and the shell. A **server** process hosts **sessions**; each session holds **windows** (like tabs), and each window can be split into **panes**. The shells are children of the `tmux` server, not of the SSH connection, which is why they outlive it.

<figure markdown>
![tmux as nested containers. A tmux server, which keeps running when you disconnect, holds two sessions: Incident-123 and Maintenance. Session Incident-123 holds Window 1: Logs and Window 2: Editor. Window 1 is split into two panes, one running tail -f access.log and one running htop. One session per task: detach from one, attach to another.](../images/tmux/nesting.svg){ width="900" }
<figcaption>Server, session, window, pane: each one contains the next.</figcaption>
</figure>

## The Prefix Key

Most `tmux` shortcuts start with a **prefix**, `Ctrl+b` by default: press the prefix, release it, then press the command key. "Split" names are a common source of confusion, so this page names them by result:

<div class="grid cards" markdown>

-   :material-window-maximize: **Window Management**

    ---

    **Why it matters:** Different tasks (logs, editing, monitoring) get separate "tabs" within one SSH session.

    - `Prefix` + `c`: Create a new window
    - `Prefix` + `n` / `p`: Next/Previous window
    - `Prefix` + `0-9`: Jump to specific window

-   :material-columns: **Pane Management**

    ---

    **Why it matters:** Logs and a working shell sit side by side in the same view.

    - `Prefix` + `%`: Split side by side (left and right; `split-window -h`)
    - `Prefix` + `"`: Split stacked (top and bottom; `split-window -v`)
    - `Prefix` + `Arrow Keys`: Move between panes
    - `Prefix` + `z`: Zoom (maximize) the current pane

-   :material-content-save: **Session Management**

    ---

    **Why it matters:** Work persists across dropped connections and closed laptops (not server reboots: the `tmux` server dies with the machine).

    - `tmux ls`: List running sessions
    - `tmux attach`: Reconnect to the last session
    - `Prefix` + `d`: Detach (disconnect without killing)

</div>

## Why Tmux Matters for Platform Work

For platform work, `tmux` provides **resilience** (work survives the connection) and **multitasking** (several views at once), and each shows up in a common scenario:

### Common Scenarios

=== ":material-wifi-off: Connection Resilience"

    Run risky operations (a package upgrade, a database migration) inside a `tmux` session. If the VPN drops or the Wi-Fi flutters, the operation continues on the server; reconnect and the same terminal is there, mid-command.

    ```bash title="Protect a Risky Operation from a Dropped Connection" linenums="1"
    tmux new -s migration
    # run the risky command here
    # connection drops? reconnect from any terminal:
    tmux attach -t migration
    ```

=== ":material-monitor-dashboard: Incident War Room"

    Split one window into four quadrants (logs, resource usage, cluster state, and a free shell):

    - **Top Left**: `tail -f` the error logs
    - **Top Right**: `htop` for system resources
    - **Bottom Left**: `kubectl get pods -w`
    - **Bottom Right**: A shell for active troubleshooting

    ```bash title="Build the Four-Pane Layout" linenums="1"
    tmux new -d -s incident-123                 # (1)!
    tmux split-window -h -t incident-123        # (2)!
    tmux split-window -v -t incident-123        # (3)!
    tmux split-window -v -t incident-123:0.0    # (4)!
    tmux attach -t incident-123
    ```

    1. Create the session detached (`-d`), so the following commands can shape it before attaching.
    2. Split side by side: left and right halves.
    3. Split the active (right) pane top and bottom: three panes so far.
    4. Split pane 0 (the left half) top and bottom: four quadrants.

    Type each pane's command after attaching, or pass it as the last argument to `split-window`. [Multiple AI CLIs, One tmux Session](multiple_ai_clis_tmux.md) uses the same mechanics to put AI assistants side by side.

=== ":material-account-group: Shared Troubleshooting"

    Two people logged into the same server account can attach to the same `tmux` session and see each other's typing in real time: screen sharing for pair-debugging, with no extra software.

    ```bash title="Attach to a Shared Session" linenums="1"
    tmux attach -t shared-debug
    ```

    Both run this against the same session name. `tmux attach -r` attaches read-only, for someone who should watch but not type. Sharing across *different* accounts needs the server socket opened up (`server-access` in `tmux` 3.3 and later); keep in mind that anyone attached can type into a root shell if one is open.

## Practice Problems

??? question "Practice Problem 1: The Panic Button"

    You're inside `tmux` and everything is frozen. How do you kill the entire session and get back to your normal shell?

    ??? tip "Solution"

        Press `Prefix` + `:`, type `kill-session`, and press `Enter`; this ends the session and every program in it. If the session doesn't respond at all, run `tmux kill-session -t <name>` from another terminal. `tmux kill-server` also works, but it ends *every* session on that server, including other people's work under the same account.

??? question "Practice Problem 2: Finding Your Way"

    You have 10 windows open in a session and forgot which one has your editor. What's the fastest way to see a list of all windows and pick one?

    ??? tip "Solution"

        Press `Prefix` + `w`. This opens an interactive tree of sessions and windows, with a preview of each. Use the arrow keys to navigate and `Enter` to switch. Naming windows as you create them (`Prefix` + `,` renames the current one) makes the list readable.

## Key Takeaways

| Action | Command / Shortcut |
|:-------|:-------------------|
| **Prefix** | `Ctrl+b` (Default) |
| **New Session** | `tmux new -s <name>` |
| **Detach** | `Prefix` + `d` |
| **Attach** | `tmux attach -t <name>` |
| **Split side by side** | `Prefix` + `%` (`split-window -h`) |
| **Split stacked** | `Prefix` + `"` (`split-window -v`) |
| **Zoom Pane** | `Prefix` + `z` |

## What's Next

- **[FZF Mastery: The Interactive Glue](fzf_advanced.md)** — picking pods, branches and files to act on without typing exact names.
- **[Multiple AI CLIs, One tmux Session](multiple_ai_clis_tmux.md)** — the same pane mechanics, applied to cross-checking AI assistants.

## Further Reading

### Official Documentation

- [tmux Wiki](https://github.com/tmux/tmux/wiki) - The official documentation and FAQ.
- [tmux(1)](https://man7.org/linux/man-pages/man1/tmux.1.html) - The manual page: every command and option.

### Related Tools & Alternatives

- [tmate](https://github.com/tmate-io/tmate) - Terminal sharing built on `tmux`; sessions relay through tmate's servers unless you host your own.
- [tmux-resurrect](https://github.com/tmux-plugins/tmux-resurrect) - Saves and restores a session's layout and programs across reboots.

### Deep Dives

- [The Tao of Tmux](https://leanpub.com/the-tao-of-tmux/read) - A free book on `tmux` concepts and workflows.
