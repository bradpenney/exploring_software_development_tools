---
date: "2026-08-05 10:15"
title: "Vim Survival Mode: The Bare Essentials"
description: "When vi is the only editor on a server, four steps (insert, escape, save, quit) get a fix in and out, without the rest of Vim's learning curve."
---

# Vim Survival Mode

<!-- PATHWAY_ROADMAP:START -->
<div class="pathway-pills" markdown>
:material-map-marker-path: <span class="pathway-pills__label">Part of a pathway:</span> [Debugging With Nothing But a Terminal](https://bradpenney.io/pathways/nothing-but-a-terminal){: .pathway-pill }
</div>

??? abstract ":material-map-legend: Consult the map"

    <div class="grid cards" markdown>

    -   :material-console: __Debugging With Nothing But a Terminal__ — step 12 of 19

        ---

        ← [`yq`: Wrangling YAML](https://tools.bradpenney.io/essentials/yq_wrangling_yaml/) · **you are here** · [tmux](https://tools.bradpenney.io/efficiency/tmux/) →

        [Start the pathway →](https://bradpenney.io/pathways/nothing-but-a-terminal)

    </div>
<!-- PATHWAY_ROADMAP:END -->

On a remote server, the editor that's installed is usually `vi`: often Vim itself, sometimes a minimal build (`vim-tiny`, BusyBox `vi`) that behaves the same for the basics. Opened cold, it seems broken: typed letters run commands instead of appearing, and there's no visible way out. **That's modal editing, and five minutes of it is enough.**

Vi (and its successor Vim) ships with almost every Unix-like system, which is why it's worth knowing even for people who never use it daily. (Minimal container images may have no editor at all; there, change the image or its configuration instead of editing a running container.) This page covers the modes, the four-step survival sequence, a few motions and edits, and one realistic hotfix from open to reload.

## The Most Important Rule: Modal Editing

Unlike Notepad or VS Code, Vim is **modal**: the same key does different things depending on the current mode.

<figure markdown>
![Vim's modes around Normal mode, where you move, delete and copy. Press i to enter Insert mode and type text; press : to enter Command mode for :w, :q, :wq and :q!; press v to enter Visual mode and select text. Esc returns to Normal from each, and Enter also leaves Command mode. Lost? Press Esc, then you are in Normal mode.](../images/vim_survival_mode/modes.svg){ width="900" }
<figcaption>Normal mode is home; Esc always leads back to it.</figcaption>
</figure>

1.  **Normal Mode**: For moving around and deleting text. **This is the default.**
2.  **Insert Mode**: For actually typing text.
3.  **Command Mode** (Vim's docs say "Command-line mode"): For saving, quitting, and other editor-wide actions, typed after `:`.

## Quick Start: Get Productive in 5 Minutes

These four steps are the whole survival kit:

1.  **Get in**: `vi <filename>`
2.  **Type stuff**: Press `i` (to enter Insert Mode), then type your changes.
3.  **Stop typing**: Press `Esc` (to return to Normal Mode).
4.  **Get out**: Type `:wq` and press `Enter` to save and quit. (Or `:q!` to quit without saving).

## Essential Motions

In Normal Mode, letter keys move the cursor and edit text instead of typing it:

<div class="grid cards" markdown>

-   :material-cursor-move: **Basic Navigation**

    ---

    **Why it matters:** These keys work in every `vi`, including the minimal builds where arrow keys misbehave.

    - `h` (left), `j` (down), `k` (up), `l` (right)
    - `w`: Move forward one word
    - `b`: Move back one word

-   :material-format-vertical-align-top: **Jumping Around**

    ---

    **Why it matters:** They cross a large config file or long log in one keystroke.

    - `gg`: Go to the top of the file
    - `G`: Go to the bottom of the file
    - `0`: Go to start of line
    - `$`: Go to end of line

-   :material-eraser: **Quick Edits**

    ---

    **Why it matters:** They fix mistakes without entering Insert Mode.

    - `x`: Delete a single character
    - `dd`: Delete the entire line
    - `u`: Undo the last change

</div>

## Why Vim Matters for Platform Work

Platform work happens on headless servers (no graphical interface) reached over SSH, where `vi` is almost always present and nothing else may be. Knowing the survival sequence means no editor is ever a blocker. Vim also appears unannounced: `git commit` without `-m`, `crontab -e`, `kubectl edit`, and `visudo` all open the default editor, which is often `vi`.

### Common Scenarios

Three tasks cover most survival-mode use:

=== ":material-alert: Hotfix in Production"

    A reverse proxy returns `502 Bad Gateway` because its `proxy_pass` line points at port `8081` while the app listens on `8080`, and the fix is one character:

    1. `sudo vi /etc/nginx/conf.d/app.conf`
    2. `/proxy_pass` then `Enter` (search for the line)
    3. Move the cursor onto the wrong digit and press `r` then `0` (replace one character, staying in Normal Mode)
    4. `:wq` (save and quit)
    5. `sudo nginx -t && sudo systemctl reload nginx` (validate the syntax, then load the new config; saving the file alone changes nothing)

    This ends the immediate outage; it isn't the fix of record. Make the identical edit in the Git-tracked source, commit it, and let the pipeline apply it. If configuration management runs first, it overwrites the hand edit, which is the point: a break-glass edit shouldn't become permanent, undocumented drift.

=== ":material-text-search: Searching Logs"

    In a large file, search instead of scrolling:

    - `/pattern`: Search forward for "pattern"
    - `?pattern`: Search backward
    - `n`: Go to the next match
    - `N`: Go to the previous match

=== ":material-content-copy: Copy/Paste (Vim Style)"

    Vim calls copying "yanking" and pasting "putting":

    - `yy`: "Yank" (copy) a line
    - `p`: "Put" (paste) after the cursor
    - `P`: "Put" (paste) before the cursor

## Practice Problems

??? question "Practice Problem 1: Getting Unstuck"

    You've typed a bunch of random keys and now Vim is beeping at you and showing weird symbols. How do you get back to a clean state where you can quit?

    ??? tip "Solution"

        Press `Esc` a couple of times, which always ends in **Normal Mode**. Then type `:q!` and `Enter` to quit, discarding every change since the last save. (If you'd saved accidental edits, reopen the file and press `u` to undo them, or restore it from Git.)

??? question "Practice Problem 2: Deleting Text"

    You need to remove 5 lines of a config file. What's the fastest way to do it in Normal Mode?

    ??? tip "Solution"

        Type `5dd`. In Vim, many commands can be preceded by a number to repeat the action that many times. `dd` deletes a line, so `5dd` deletes five.

## Key Takeaways

| Key | Action |
|:----|:-------|
| `i` | Enter **Insert Mode** |
| `Esc` | Return to **Normal Mode** |
| `:w` | Write (Save) the file |
| `:q` | Quit |
| `:wq` | Save and Quit |
| `:q!` | Quit without saving |
| `/text` | Search for "text" |
| `u` | Undo the last change |

## What's Next

- **[Terminal Multiplexing with tmux](../efficiency/tmux.md)** — keeping a terminal session alive when the SSH connection drops.

## Further Reading

### Official Documentation

- `vimtutor` - Run this command in a terminal for an interactive tutorial of about 30 minutes, shipped with Vim.
- [Vim Help](https://vimhelp.org/) - Online version of Vim's internal documentation.

### Related Tools & Alternatives

- [Neovim](https://neovim.io/) - A fork of Vim with modern defaults and Lua configuration.
- [Nano](https://www.nano-editor.org/) - A simpler, non-modal terminal editor (but not always installed).

### Deep Dives

- [Vim Adventures](https://vim-adventures.com/) - A game that teaches Vim motions.
