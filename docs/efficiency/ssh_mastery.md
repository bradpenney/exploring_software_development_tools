---
date: "2026-08-05 09:00"
title: "SSH Mastery: Config, Tunnels, and Jump Hosts"
description: "Beyond ssh user@host: key-based auth done safely, ~/.ssh/config aliases, ProxyJump through bastions, connection reuse, and the shortcuts worth knowing."
---

# SSH Mastery: Beyond Simple Connections

<!-- PATHWAY_ROADMAP:START -->
<div class="pathway-pills" markdown>
:material-map-marker-path: <span class="pathway-pills__label">Part of a pathway:</span> [Debugging With Nothing But a Terminal](https://bradpenney.io/pathways/nothing-but-a-terminal){: .pathway-pill }
</div>

??? abstract ":material-map-legend: Consult the map"

    <div class="grid cards" markdown>

    -   :material-console: __Debugging With Nothing But a Terminal__ — step 1 of 19

        ---

        ← *(first step)* · **you are here** · [Terminal Diagnostics](https://tools.bradpenney.io/essentials/terminal_diagnostics/) →

        [Start the pathway →](https://bradpenney.io/pathways/nothing-but-a-terminal)

    </div>
<!-- PATHWAY_ROADMAP:END -->

Platform teams routinely manage dozens of servers across several environments, some reachable only through a jump host. Typed by hand, every connection looks like `ssh -i ~/.ssh/prod-key.pem ec2-user@10.0.4.122`, and every private host takes two logins. **SSH's client configuration removes nearly all of that.**

SSH (Secure Shell) is the primary interface for remote platform work. This page covers connecting directly and through a jump host, setting up key-based authentication safely, the `~/.ssh/config` file that turns long commands into short aliases, connection reuse, and three shortcuts worth knowing. Port forwarding gets a short treatment here; [SSH Tunnels Explained](https://networking.bradpenney.io/essentials/tunneling/ssh_tunnels/) on the Networking site covers it in depth.

## Installation

Every major platform ships the OpenSSH client:

=== ":material-linux: Linux"

    ```bash title="Install OpenSSH Client" linenums="1"
    # Debian/Ubuntu
    sudo apt-get update && sudo apt-get install openssh-client

    # RHEL/CentOS/Fedora
    sudo dnf install openssh-clients
    ```

=== ":material-apple: macOS"

    OpenSSH ships with macOS out of the box — no install needed. Verify with:

    ```bash title="Check for SSH" linenums="1"
    ssh -V
    ```

=== ":material-microsoft-windows: Windows"

    Windows 10 (version 1809 and later) and Windows 11 include the OpenSSH client as an optional feature, installed by default on current builds. If `ssh` isn't found, add it from an elevated PowerShell:

    ```powershell title="Enable OpenSSH Client on Windows" linenums="1"
    Get-WindowsCapability -Online | Where-Object Name -like 'OpenSSH.Client*'
    Add-WindowsCapability -Online -Name OpenSSH.Client~~~~0.0.1.0
    ```

    Alternatively, use the client bundled with [Git for Windows](https://gitforwindows.org/) or WSL.

## The Basics: Direct and Jump-Host Connections

`ssh user@hostname` connects you to `hostname` as `user`, prompting for a password or falling back to a key your agent already knows about. Point at a specific key file with `-i` when it isn't:

```bash title="A Basic SSH Connection" linenums="1"
ssh ec2-user@10.0.4.122
ssh -i ~/.ssh/prod-key.pem ec2-user@10.0.4.122
```

Some servers aren't reachable directly, such as a database host that only accepts connections from inside the network. The route in is a **jump host** (also called a bastion host): one hardened, publicly reachable machine that every connection into the private network passes through. `-J` chains the two hops into a single command instead of logging into the jump host and running `ssh` again from there:

```bash title="Connecting Through a Jump Host" linenums="1"
ssh -J ec2-user@jump.example.com ec2-user@10.0.4.122
```

The rest of this page removes the need to type either of those in full.

## Setting Up Key-Based Auth

Set up once, a key pair replaces the password prompt and is more secure: a password can be guessed or phished, while a key proves possession of something the server can verify without ever seeing it. The verification is a cryptographic signature, not a shared secret; [SSH: Signatures as Login](https://cs.bradpenney.io/efficiency/security/public_key_cryptography/#ssh-signatures-as-login) on the Computer Science site explains the mechanism.Setting one up is three commands:

```bash title="Set Up Key-Based Auth" linenums="1"
ssh-keygen -t ed25519 -C "your_email@example.com"  # (1)!
ssh-add ~/.ssh/id_ed25519                           # (2)!
ssh-copy-id user@host                               # (3)!
```

1.  Generates a new key pair. `ed25519` is the modern choice: smaller and faster than RSA at equivalent security. **Set a passphrase when prompted**; it encrypts the private key on disk, so a copied laptop backup or stolen file isn't a working credential.
2.  Loads the key into the running agent, so the passphrase is typed once per session instead of on every connection.
3.  Copies the **public** key to the server's `~/.ssh/authorized_keys`, the one-time step that enables key login from then on. The public key was never a secret, so this is safe over any network, provided the host key check below was done properly.

![Running ssh-keygen to generate a new ed25519 key pair, showing the save location and fingerprint](../images/terminal/ssh_keygen.gif)

Two related steps complete the setup:

- **Verify the host key on first connection.** The first `ssh` to a new server shows its key fingerprint and asks whether to trust it. Typing `yes` without checking it defeats SSH's protection against impersonation; compare the fingerprint with one published by the server's owner (cloud consoles show it, and on the server `ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub` prints it). A later `REMOTE HOST IDENTIFICATION HAS CHANGED` warning means stop and find out why, not delete the line from `known_hosts`.
- **Disable password logins on servers you run.** Once key login works, set `PasswordAuthentication no` (and `KbdInteractiveAuthentication no`) in `/etc/ssh/sshd_config`, check it with `sudo sshd -t`, and reload `sshd` while keeping the current session open, so a mistake can still be fixed.

With authentication settled, the config file gives control over how each host connects: a short name instead of an IP, a specific key per server, jump hosts folded in.

## The Secret Weapon: `~/.ssh/config`

The SSH config file turns both patterns above, direct and jump-host, into named aliases with their own settings, so `ssh prod-db` or `ssh internal-svc` is all that needs typing.

```bash title="Example SSH Config" linenums="1"
# A specific server
Host prod-db
    HostName 10.0.4.122
    User ec2-user
    IdentityFile ~/.ssh/prod-key.pem

# The jump host itself
Host jump-host
    HostName jump.example.com
    User ec2-user

# Connecting through a jump host
Host internal-svc
    HostName 192.168.1.50
    ProxyJump jump-host  # (1)!

# Defaults for everything, last
Host *  # (2)!
    ServerAliveInterval 60
    AddKeysToAgent yes
```

1.  Routes the connection through another host: the config-file equivalent of the `-J` flag from the last section.
2.  For each setting, `ssh` uses the **first** value it finds, reading top to bottom. A `Host *` block at the top would override every specific host below it (a `User` set there wins over `prod-db`'s own), so general defaults go last. `ssh -G prod-db` prints the settings a host actually resolves to.

The `internal-svc` entry does real work: the client connects to the jump host first, then rides that connection to the private host on the other side, all in one `ssh internal-svc` command.

<figure markdown>
![ProxyJump across three networks. From your laptop, ssh internal-svc first opens an SSH connection to jump-host, the one machine reachable from outside. The session to internal-svc, 192.168.1.50 on the private subnet, rides inside that first connection and is encrypted end to end: the jump host forwards the bytes but cannot read them.](../images/ssh_mastery/jump_host.svg){ width="900" }
<figcaption>Two hops, one command, and nothing readable on the jump host.</figcaption>
</figure>

"Tunnel" here means exactly what it sounds like: your second connection, to `internal-svc`, doesn't open its own path to the private subnet — it rides inside the first connection, to the jump host, which is the only one that actually needed network access to both sides. None of this requires a manual two-step login; `ProxyJump` folds the hop into the one command. (`-L`, `-R`, and `-D` forwarding work the same way for non-SSH traffic; see [SSH Tunnels Explained](https://networking.bradpenney.io/essentials/tunneling/ssh_tunnels/) on the Networking site.) `IdentityFile` in the `prod-db` entry points at the key you set up in the last section, so each alias remembers which key goes with which host.

## Why SSH Mastery Matters for Platform Work

Production networks are deliberately hard to reach: private subnets, bastions, and firewalls that allow only SSH. A well-kept config file makes that restricted network as easy to work in as a local one, without weakening any of the restrictions.

### Common Scenarios

Three configurations come up constantly:

=== ":material-pipe: Local Port Forwarding"

    Reach a remote service (a database or a web UI) as if it were running locally:

    ```bash title="Tunnel to Remote DB" linenums="1"
    ssh -N -L 5432:localhost:5432 prod-db
    ```

    Point a local database client at `localhost:5432`, and SSH carries the traffic to port 5432 on `prod-db` (`-N` opens the tunnel without a remote shell). [SSH Tunnels Explained](https://networking.bradpenney.io/essentials/tunneling/ssh_tunnels/) covers which address each end listens on and how to keep tunnels safe.

=== ":material-forward: Agent Forwarding"

    Agent forwarding (`ssh -A`) lets a remote session use the keys in the local agent, for example to `git clone` from the server. The private key never leaves the laptop, but **anyone with root on that server can use the agent to authenticate as you** for as long as the session is open.

    - **Don't** copy private keys to the server.
    - **Prefer** `ProxyJump` for reaching hosts behind a bastion: it needs no forwarding at all, because authentication to the inner host happens from the laptop.
    - **For Git on a server**, use a read-only deploy key or a fetch over HTTPS with a scoped token.
    - **If `-A` is unavoidable**, use it only on hosts you trust, and add keys with `ssh-add -c` so each use asks for confirmation.

=== ":material-connection: Persistent Connections (ControlMaster)"

    Each new SSH connection repeats the key exchange and authentication, a noticeable pause when a script runs many commands against one host. Connection multiplexing reuses one connection:

    ```bash title="Reuse Connections" linenums="1"
    mkdir -p ~/.ssh/sockets && chmod 700 ~/.ssh/sockets  # (1)!
    cat >> ~/.ssh/config <<'EOF'
    Host *
        ControlMaster auto
        ControlPath ~/.ssh/sockets/%r@%h:%p
        ControlPersist 10m
    EOF
    ```

    1. `ssh` doesn't create the socket directory; without it, connections fail with `cannot bind to path`. Keep it private: anyone who can use the socket can run commands on the remote host as you.

    The first connection stays open in the background for 10 minutes after the last session closes, and later connections to the same host start instantly. Append this to the end of the file, with the other `Host *` defaults.

## Essential SSH Shortcuts

Everything above covers connecting. These three come up less often, and each solves a specific problem: recovering from a session that's stopped responding, moving a file without separate file-transfer access, and letting a colleague reach something running locally.

<div class="grid cards" markdown>

-   :material-keyboard-esc: **The Escape Sequence (`~.`)**

    ---

    **Why it matters:** A session to a frozen or unreachable server won't respond to `exit`. The escape sequence is handled by the local `ssh` client, so it closes the connection with no response needed from the far end.

    ```text title="Force-Close a Frozen SSH Session" linenums="1"
    <Enter>
    ~.
    ```

    Press `Enter` first, so the `~` starts a fresh line, then type `~` immediately followed by `.`. Nothing echoes to the screen, which is expected. (`~?` lists the other escapes.)

-   :material-file-sync: **SCP and SFTP**

    ---

    **Why it matters:** File transfer uses the same credentials and `~/.ssh/config` aliases as the SSH session, with no separate server or authentication to manage.

    ```bash title="Copy a File, Two Ways" linenums="1"
    scp local-script.sh user@host:/tmp/
    sftp user@host
    ```

    `scp` is a one-line copy; `sftp` opens an interactive session for browsing and moving several files. Since OpenSSH 9.0, `scp` itself uses the SFTP protocol underneath.

-   :material-monitor-share: **Remote Port Forwarding (`-R`)**

    ---

    **Why it matters:** It lets someone else reach a service running on *your* laptop, through a server they already have access to. Use it with caution: this exposes a local port.

    ```bash title="Expose a Local Server Through a Remote Host" linenums="1"
    ssh -R 9000:localhost:3000 shared-host
    ```

    By default the server binds port 9000 to its own loopback address, so only users logged into `shared-host` can reach it. This is one of the SSH forwarding modes; [SSH Tunnels Explained](https://networking.bradpenney.io/essentials/tunneling/ssh_tunnels/) on the Networking site covers the others and the one idea underneath all of them.

</div>

## Practice Problems

??? question "Practice Problem 1: ProxyJump vs. SSH Tunnels"

    You need to reach a server in a private subnet. You can SSH into a jump host in the public subnet. What is the modern, cleanest way to configure this in your `~/.ssh/config`?

    ??? tip "Solution"

        Use `ProxyJump`, the config-file version of the `-J` flag, so the jump host never needs typing again:

        ```bash title="ProxyJump Entry"
        Host private-server
            HostName 10.0.1.5
            ProxyJump jump-host
        ```

        It's simpler and safer than the alternatives: logging into the jump host and running `ssh` again from there (which needs keys or agent forwarding on the jump host), or hand-building a port forward. Authentication to `private-server` happens from your laptop, and the jump host only relays encrypted bytes.

??? question "Practice Problem 2: Security"

    Is it safe to use SSH Agent Forwarding (`-A`) when connecting to a server you don't fully trust?

    ??? tip "Solution"

        **No.** The private key is never copied to the server, but anyone with root access there can use the forwarded agent socket to authenticate as you for as long as the session is open. Use `ProxyJump` to reach hosts beyond it instead, and reserve `-A` for infrastructure you trust.

## Key Takeaways

| Feature | Flag / Setting | Purpose |
|:--------|:---------------|:--------|
| **Local Tunnel** | `-L` | Access remote service locally |
| **Jump Host** | `-J` or `ProxyJump`| Connect through an intermediary host |
| **Agent Forwarding**| `-A` | Use local keys on a remote host; risky on untrusted servers, prefer `ProxyJump` |
| **Host key check** | First-connection prompt | Verify the fingerprint; never blind `yes` |
| **Config order** | First value wins | Put `Host *` defaults last |
| **Config File** | `~/.ssh/config` | Alias and simplify connections |
| **Kill Session** | `Enter ~ .` | Emergency disconnect |

## What's Next

- **[Terminal Multiplexing with tmux](tmux.md)** — sessions that survive the SSH connection dropping.
- **[Terminal Diagnostics: The SRE's Vital Signs](../essentials/terminal_diagnostics.md)** — what to check first once you've reached the box during an incident.
- **[SSH Tunnels Explained (networking.bradpenney.io)](https://networking.bradpenney.io/essentials/tunneling/ssh_tunnels/)** — local, remote and dynamic forwarding in depth.

## Further Reading

### Official Documentation

- [OpenSSH Official Site](https://www.openssh.com/) - The home of the project.
- [ssh_config(5)](https://man.openbsd.org/ssh_config) - Every client configuration option.
- [sshd_config(5)](https://man.openbsd.org/sshd_config) - The server options, including `PasswordAuthentication`.

### Related Tools & Alternatives

- [Mosh](https://mosh.org/) - A remote terminal that survives roaming and intermittent connections.
- [Ansible](https://docs.ansible.com/) - Configuration management that runs over SSH and reads the same `~/.ssh/config`.

### Deep Dives

- [Public-Key Cryptography: The Theory Under TLS](https://cs.bradpenney.io/efficiency/security/public_key_cryptography/) - The theory behind how SSH keys keep you secure.
