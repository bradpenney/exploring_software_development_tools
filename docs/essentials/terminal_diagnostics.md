---
date: "2026-08-05 09:15"
title: "Terminal Diagnostics: The First 60 Seconds of an Incident"
description: "Six checks in order (uptime, free, df, iostat, ss, dmesg) turn a vague 'something's slow' into a specific bottleneck within a minute of logging in."
---

# Terminal Diagnostics: The SRE's Vital Signs

<!-- PATHWAY_ROADMAP:START -->
<div class="pathway-pills" markdown>
:material-map-marker-path: <span class="pathway-pills__label">Part of a pathway:</span> [Debugging With Nothing But a Terminal](https://bradpenney.io/pathways/nothing-but-a-terminal){: .pathway-pill }
</div>

??? abstract ":material-map-legend: Consult the map"

    <div class="grid cards" markdown>

    -   :material-console: __Debugging With Nothing But a Terminal__ — step 2 of 19

        ---

        ← [SSH Mastery](https://tools.bradpenney.io/efficiency/ssh_mastery/) · **you are here** · [Pipes and Redirection](https://linux.bradpenney.io/essentials/pipes_and_redirection/) →

        [Start the pathway →](https://bradpenney.io/pathways/nothing-but-a-terminal)

    </div>
<!-- PATHWAY_ROADMAP:END -->

When users report timeouts and even the shell prompt feels sluggish, the first minute on the server decides whether the investigation is guided or guesswork. **The question is which resource is exhausted: CPU, memory, disk, or network.**

A handful of standard Linux commands answer that, each in a second or two. This page gives them as an ordered checklist with a pass/fail signal for each, then covers the gotchas in the three most misread checks (load average, memory, disk), common incident scenarios, and the modern replacements worth knowing. The idea of a fixed first-minute checklist follows Brendan Gregg's [Linux performance](https://www.brendangregg.com/linuxperf.html) work.

## Installation

`uptime`, `top`, `free`, `df`, `dmesg`, and `ss` ship with mainstream Linux distributions. Two tools in the checklist don't:

=== ":material-linux: Debian/Ubuntu"

    ```bash title="Install htop and sysstat" linenums="1"
    sudo apt-get update && sudo apt-get install htop sysstat
    ```

=== ":material-linux: RHEL/CentOS/Fedora"

    ```bash title="Install htop and sysstat" linenums="1"
    sudo dnf install htop sysstat
    ```

`sysstat` is what provides `iostat`. Without it, skip straight to `ss` and `dmesg` in the checklist below.

## Quick Start: The "First 60 Seconds" Checklist

Run these in order on arrival. A command without a pass/fail signal is little use mid-incident, so each row says what to look for:

| # | Check | Command | Looks fine | Investigate further |
|:--|:------|:--------|:-----------|:---------------------|
| 1 | Load & CPU | `uptime`, `nproc` | Load average below the core count | Above the core count: CPU-bound, or I/O-bound if the CPU is idle (step 4) |
| 2 | Memory | `free -h` | `available` is a healthy share of `total` | `available` low **and** shrinking: real memory pressure |
| 3 | Disk space | `df -h`, `df -i` | Well under 100% of space and inodes | Either at or near 100%: writes start failing |
| 4 | Disk I/O | `iostat -xz 1` (needs `sysstat`) | Low `%util`, low `await` | `%util` near 100% and `await` climbing: I/O-bound |
| 5 | Network | `sudo ss -tulpn` | The expected ports are listening | An expected port is missing, or an unexpected one is present |
| 6 | Kernel logs | `sudo dmesg -T \| tail -n 50` | Nothing recent | OOM-killer messages, hardware errors, or repeated timeouts |

Steps 5 and 6 need `sudo`: without root, `ss -p` shows the owning process only for your own sockets, and most distributions restrict `dmesg` to root (`kernel.dmesg_restrict=1`; `journalctl -k` is the alternative for users in the `systemd-journal` or `adm` group).

The order rules out one category at a time:

<figure markdown>
![The first 60 seconds when a system feels slow, as a cascade. Is the load average above the CPU core count? Yes: CPU-bound, use htop sorted by CPU. No: is available memory actually low? Yes: memory-bound, use free -h. No: is the disk near 100% full? Yes: disk-bound, use df -h and du -sh. No: check the network with ss -tulpn.](../images/terminal_diagnostics/first_60_seconds.svg){ width="900" }
<figcaption>CPU, then memory, then disk, then network.</figcaption>
</figure>

## Essential Diagnostic Tools

Three of the six steps deserve a closer look, because each has a common misreading:

<div class="grid cards" markdown>

-   :material-speedometer: **Load Average**

    ---

    **Why it matters:** It's the fastest whole-system signal, with no interactive tool to launch.

    ```bash title="Check Load Average" linenums="1"
    uptime
    # 14:32:01 up 3 days, 2:15, 1 user, load average: 8.42, 6.10, 4.85
    nproc
    # 4
    ```

    ![Running uptime to check load average, then nproc to see the core count to compare it against](../images/terminal/load_average.gif)

    **Key insight:** The three numbers are 1-, 5- and 15-minute averages; compare the first to the core count from `nproc`. `8.42` on a 4-core box means work is queuing; on a 16-core box it's unremarkable. Linux counts tasks waiting on disk or NFS (uninterruptible sleep, state `D`) as well as runnable ones, so a high load with an idle CPU in `top` points at I/O, not CPU ([Brendan Gregg explains why](https://www.brendangregg.com/blog/2017-08-08/linux-load-averages.html)). `htop` or `top` then shows *which* process is responsible.

-   :material-memory: **free -h**

    ---

    **Why it matters:** It shows total, used, and available memory in human-readable units.

    ```bash title="Check Memory" linenums="1"
    free -h
    #                total        used        free      shared  buff/cache   available
    # Mem:            15Gi       3.2Gi       100Mi       212Mi        12Gi        11Gi
    # Swap:          8.0Gi          0B       8.0Gi
    ```

    **Key insight:** A `free` of only 100Mi is normal; `available` (11Gi) is the column that matters. Linux uses otherwise idle RAM as disk cache and reclaims it when a process needs memory.

-   :material-harddisk: **df -h and du -sh**

    ---

    **Why it matters:** `df` shows filesystem usage; `du` finds which directory is using the space.

    ```bash title="Find What's Filling the Disk" linenums="1"
    df -h /
    # Filesystem      Size  Used Avail Use% Mounted on
    # /dev/sda1        50G   48G  2.0G  97% /
    sudo du -xsh /var/log/* | sort -rh | head -5
    ```

    **Key insight:** A full disk often causes silent failures in databases and logging agents. `du` sorted by size finds the culprit directory in one line (`-x` stays on one filesystem; `sudo` reads directories your user can't). `df -i` checks inodes too: millions of small files can exhaust them while space remains.

</div>

## Why Diagnostics Matter for Platform Work

Incident response starts with measurement: before changing anything, establish which resource is exhausted. In a distributed system, ruling out "this server is full" or "this process is being OOM-killed" in a minute narrows the search to the network or a dependency.

### Common Scenarios

Three situations come up often enough to have a known first move:

=== ":material-fire: High CPU Usage"

    Identify the process hogging the CPU:

    - Run `htop`.
    - Press `P` to sort by CPU usage.
    - For a Java or Python app, suspect a tight loop or heavy garbage collection (GC).
    - `sudo perf top -p <pid>` samples which functions are using the CPU, with little overhead.
    - `sudo strace -fp <pid>` shows the system calls the process is making in real time, but `strace` stops the process at every call and can slow it many times over: use it briefly, and with care on a production service.

=== ":material-lan-check: Port Conflicts"

    A new web server container won't start because "address already in use":

    - `sudo ss -tlpn 'sport = :80'`
    - This shows which process, with its process ID (PID), is already listening on port 80 (the filter avoids matching `:8080`).
    - `ss` replaces the older `netstat`.

=== ":material-file-alert: Ghost Files"

    `df` says the disk is full, but `du` can't find the files?

    - A process might be holding a deleted file open.
    - `sudo lsof +L1` lists deleted files still consuming space because a process holds them open. Restarting (or signalling the process to reopen its logs) releases the space.

## Key Diagnostic Commands

Most of these commands have a faster or friendlier modern replacement worth knowing:

| Command | Purpose | Modern Alternative |
|:--------|:--------|:-------------------|
| `uptime` | One-line load average check | — |
| `top` | Interactive, live process monitor | `htop`, `btop` |
| `netstat`| Network connections | `ss` |
| `ifconfig`| Interface config | `ip addr` |
| `find` | Finding files | `fd` |
| `du` | Disk usage per dir | `dust` |
| `tail -f`| Follow logs | `journalctl -fu <unit>` for systemd services |

## Practice Problems

??? question "Practice Problem 1: Identifying Memory Pressure"

    You run `free -h` and see that `free` is 100MB, but `available` is 4GB. Should you be worried about an Out-of-Memory (OOM) event?

    ??? tip "Solution"

        **No.** Linux uses otherwise idle RAM for disk caching. The `available` column is the one that matters: it estimates how much memory new processes can get without swapping. Worry when `available` is low and still falling.

??? question "Practice Problem 2: Finding a Process"

    You need the PID of a running process named `sidekiq` so you can stop it. What's the fastest command?

    ??? tip "Solution"

        ```bash title="Find a Process by Name" linenums="1"
        pgrep -af sidekiq
        ```

        `pgrep` finds the PID, and `-af` shows the full command line so you can be sure you're targeting the right instance. Stop it with a plain `kill <pid>` (SIGTERM) first, which lets it shut down cleanly; `kill -9` is a last resort.

## What's Next

- **[Pipes and Redirection (linux.bradpenney.io)](https://linux.bradpenney.io/essentials/pipes_and_redirection/)** — chaining these commands together instead of running them one at a time.
- **[grep (linux.bradpenney.io)](https://linux.bradpenney.io/essentials/grep/)** — once the box itself is ruled out, finding what the logs say.

## Further Reading

### Official Documentation

- [proc(5) man page](https://man7.org/linux/man-pages/man5/proc.5.html) - The `/proc` filesystem these tools read their numbers from.

### Related Tools & Alternatives

- [btop](https://github.com/aristocratos/btop) - A resource monitor showing CPU, memory, disks, network and processes in one screen.
- [Glances](https://nicolargo.github.io/glances/) - A cross-platform monitoring tool with a web and API mode.

### Deep Dives

- [Brendan Gregg: Linux Performance](https://www.brendangregg.com/linuxperf.html) - Tool maps, checklists and talks on Linux performance analysis.
- [Linux Load Averages: Solving the Mystery](https://www.brendangregg.com/blog/2017-08-08/linux-load-averages.html) - Why Linux counts uninterruptible I/O in the load average.
- [How the OS Scheduler Actually Decides](https://cs.bradpenney.io/efficiency/systems/os_scheduler/) - How the OS decides which process gets CPU time, the mechanism behind the load average this article tells you to check first.
