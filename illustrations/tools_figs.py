#!/usr/bin/env python3
"""Figures for the published Essentials and Efficiency articles.

Every command, host, filename and output line is the article's own; where a
figure needs sample data the article doesn't give (the jq input, the yq file
contents), it is labelled illustrative in the figure itself.

One fact drawn from how the tool works: with ProxyJump the SSH session to the
target is encrypted end to end, and the jump host only forwards the bytes.

Usage:
    python3 illustrations/tools_figs.py
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from kit import BLUE, PURPLE, TEAL, YELLOW, arrow, card, chooser, code, curve, halo, node  # noqa: E402
from style3d import (AMBER, AMBER_LIGHT, GREEN, MUTED, RED, TEXT, box3d, common_defs,  # noqa: E402
                     panel, render_all, shade, svg, text)

IMG = HERE.parent / "docs" / "images"
GREY = "#718096"


def frame(w, h, title):
    return [common_defs(), panel(15, 15, w - 30, h - 30), text(w / 2, 48, title, 16, AMBER_LIGHT, weight="bold")]


def label(x, y, s, col, size=11, anchor="middle", **kw):
    return halo(text(x, y, s, size, col, anchor, **kw))


# inspecting_http_traffic.md -------------------------------------------------------------------------------------
def http_layers():
    w, h = 900, 470
    parts = frame(w, h, "curl -v shows every layer; a plain response shows only the last")
    layers = (("DNS lookup", "*   Trying 203.0.113.10:443...", GREY),
              ("TLS handshake + certificate", "* Server certificate: CN=api.example.com", GREY),
              ("Headers curl sent  ( > )", "> Authorization: Bearer abc123", BLUE),
              ("Status + headers received  ( < )", '< WWW-Authenticate: Bearer error="invalid_token"', YELLOW),
              ("Response body", '{"error":"token expired"}', GREEN))
    for i, (name, line, col) in enumerate(layers):
        y = 100 + i * 64
        parts.append(f'<rect x="60" y="{y}" width="300" height="48" rx="10" fill="{shade(col, -0.55)}" '
                     f'stroke="{col}" stroke-width="2"/>')
        parts.append(code(80, y + 20, str(i + 1), col, 13, "start", weight="bold"))
        parts.append(text(105, y + 30, name, 13, TEXT, "start", weight="bold"))
        parts.append(code(385, y + 30, line, TEXT if i in (3, 4) else MUTED, 11, "start"))
        if i < 4:
            parts.append(arrow(210, y + 50, 210, y + 62, GREY, wdt=2))
    parts.append(f'<path d="M30,100 v300" stroke="{AMBER}" stroke-width="3"/>')
    parts.append(text(42, 425, "curl -v", 11, AMBER_LIGHT, "start", weight="bold"))
    parts.append(f'<rect x="372" y="{100 + 3 * 64 - 6}" width="500" height="60" rx="10" fill="none" stroke="{YELLOW}" '
                 f'stroke-dasharray="5 4"/>')
    parts.append(text(860, 100 + 3 * 64 + 48, "the real answer: a 401 and why", 11, YELLOW, "end", italic=True))
    parts.append(text(860, 100 + 4 * 64 + 48, "plain curl shows only this", 11, GREEN, "end", italic=True))
    return svg(w, h, "\n".join(parts),
               "The five layers of an HTTP request as curl -v shows them, each with a line from the example: 1, DNS "
               "lookup, Trying 203.0.113.10:443; 2, TLS handshake and certificate, Server certificate: "
               "CN=api.example.com; 3, the headers curl sent, marked >, such as Authorization: Bearer abc123; 4, the "
               "status and headers received, marked <, such as WWW-Authenticate: Bearer error=\"invalid_token\", the "
               "real answer: a 401 and why; 5, the response body, {\"error\":\"token expired\"}, which is all a plain "
               "curl shows.")


# tmux.md --------------------------------------------------------------------------------------------------------
def tmux_nesting():
    w, h = 900, 480
    parts = frame(w, h, "tmux nests: a server holds sessions, sessions hold windows, windows hold panes")
    parts.append(card(40, 80, 820, 370, GREY, 0.06))
    parts.append(text(60, 104, "tmux server", 14, MUTED, "start", weight="bold"))
    parts.append(text(840, 104, "keeps running when you disconnect", 11, MUTED, "end", italic=True))
    parts.append(card(60, 120, 560, 310, BLUE, 0.08))
    parts.append(text(80, 144, "Session: Incident-123", 13, BLUE, "start", weight="bold"))
    parts.append(card(80, 160, 380, 250, TEAL, 0.1))
    parts.append(text(100, 184, "Window 1: Logs", 12, TEAL, "start", weight="bold"))
    for k, (cmd, sample) in enumerate((("tail -f access.log", ("GET /api 200", "GET /api 500", "POST /login 200")),
                                       ("htop", ("CPU ▮▮▮▮▮▯▯ 61%", "Mem ▮▮▮▯▯▯▯ 38%", "PID 2231 nginx")))):
        x = 96 + k * 178
        parts.append(f'<rect x="{x}" y="198" width="168" height="196" rx="6" fill="#11151c" stroke="{GREEN}" '
                     f'stroke-width="1.5"/>')
        parts.append(text(x + 84, 216, "Pane", 11, GREEN, weight="bold"))
        parts.append(code(x + 84, 238, cmd, TEXT, 11, weight="bold"))
        for j, s in enumerate(sample):
            parts.append(code(x + 12, 268 + j * 20, s, MUTED, 10, "start"))
    parts.append(card(478, 160, 126, 250, TEAL, 0.06))
    parts.append(text(541, 184, "Window 2:", 12, TEAL, weight="bold"))
    parts.append(text(541, 202, "Editor", 12, TEAL, weight="bold"))
    parts.append(card(640, 120, 200, 120, PURPLE, 0.08))
    parts.append(text(740, 150, "Session:", 13, PURPLE, weight="bold"))
    parts.append(text(740, 170, "Maintenance", 13, PURPLE, weight="bold"))
    parts.append(text(740, 198, "its own windows", 11, MUTED, italic=True))
    parts.append(text(740, 214, "and panes", 11, MUTED, italic=True))
    parts.append(text(740, 300, "One session per task:", 12, TEXT, weight="bold"))
    parts.append(text(740, 320, "detach from one,", 11, MUTED, italic=True))
    parts.append(text(740, 336, "attach to another.", 11, MUTED, italic=True))
    return svg(w, h, "\n".join(parts),
               "tmux as nested containers. A tmux server, which keeps running when you disconnect, holds two sessions: "
               "Incident-123 and Maintenance. Session Incident-123 holds Window 1: Logs and Window 2: Editor. Window 1 "
               "is split into two panes, one running tail -f access.log and one running htop. One session per task: "
               "detach from one, attach to another.")


# git_collaboration.md -------------------------------------------------------------------------------------------
def remote_loop():
    w, h = 900, 430
    parts = frame(w, h, "One remote, many local copies: clone once, then pull and push")
    parts.append(f'<circle cx="450" cy="140" r="80" fill="url(#glow)"/>')
    parts += box3d(370, 175, 160, 50, 60, shade(PURPLE, -0.4))
    parts.append(text(470, 132, "Remote repository", 13, TEXT, weight="bold"))
    parts.append(text(450, 196, "GitHub / GitLab: the shared copy", 11, MUTED, italic=True))
    parts += box3d(150, 380, 180, 44, 60, shade(BLUE, -0.45))
    parts.append(text(260, 340, "Your local copy", 13, TEXT, weight="bold"))
    parts += box3d(570, 380, 180, 44, 60, shade(GREEN, -0.45))
    parts.append(text(680, 340, "Local commits", 13, TEXT, weight="bold"))
    parts.append(curve("M375,150 C250,150 220,230 235,305", BLUE, wdt=3))
    parts.append(label(250, 190, "git clone (once)", BLUE, 12, "end", weight="bold"))
    parts.append(label(250, 207, "git pull (daily)", BLUE, 12, "end", weight="bold"))
    parts.append(arrow(340, 355, 560, 355, AMBER, wdt=3))
    parts.append(code(450, 345, "git add + git commit", AMBER_LIGHT, 12, weight="bold"))
    parts.append(curve("M690,305 C700,220 650,150 548,145", GREEN, wdt=3))
    parts.append(label(690, 200, "git push", GREEN, 12, "start", weight="bold"))
    return svg(w, h, "\n".join(parts),
               "The remote loop. A remote repository on GitHub or GitLab is the shared copy. git clone, once, and git "
               "pull, daily, bring it down to your local copy; git add and git commit turn your edits into local "
               "commits; git push sends them back up to the remote.")


def daily_cycle():
    w, h = 900, 470
    parts = frame(w, h, "The daily rhythm: seven steps, then back to the start")
    import math
    steps = (("Sync main", "git pull origin main", BLUE), ("Create your branch", "git checkout -b feature/name", BLUE),
             ("Work and commit", "git add, git commit", TEAL), ("Push your branch", "git push origin feature/name", TEAL),
             ("Open a pull request", "on GitHub / GitLab", YELLOW), ("Code review", "teammates review", YELLOW),
             ("Merge to main", "approved and merged", GREEN))
    cx, cy, rx, ry = 450, 265, 330, 150
    pts = []
    for i in range(7):
        a = -math.pi / 2 + i * 2 * math.pi / 7
        pts.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
    parts.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="none" stroke="{AMBER}" stroke-width="3" '
                 f'stroke-opacity="0.45" stroke-dasharray="8 6"/>')
    parts.append(text(cx, cy - 6, "then sync main again", 13, AMBER_LIGHT, weight="bold"))
    parts.append(text(cx, cy + 14, "and start the next change", 11, MUTED, italic=True))
    for i, ((x, y), (t, c, col)) in enumerate(zip(pts, steps)):
        parts.append(f'<rect x="{x - 105}" y="{y - 26}" width="210" height="52" rx="10" fill="{shade(col, -0.6)}" '
                     f'stroke="{col}" stroke-width="2"/>')
        parts.append(text(x, y - 6, f"{i + 1} · {t}", 12, col, weight="bold"))
        parts.append(code(x, y + 13, c, TEXT, 10))
    return svg(w, h, "\n".join(parts),
               "The daily collaboration cycle in seven steps around a loop: 1, sync main with git pull origin main; 2, "
               "create your branch with git checkout -b feature/name; 3, work and commit with git add and git commit; "
               "4, push your branch with git push origin feature/name; 5, open a pull request on GitHub or GitLab; 6, "
               "code review by teammates; 7, merge to main once approved. Then sync main again and start the next "
               "change.")


# ssh_mastery.md -------------------------------------------------------------------------------------------------
def jump_host():
    w, h = 900, 420
    parts = frame(w, h, "ProxyJump: one command, two hops, one end-to-end session")
    zones = ((40, 250, "Your network", GREY), (300, 300, "Reachable from outside", YELLOW),
             (610, 250, "Private subnet", GREEN))
    for x, wd, t, col in zones:
        parts.append(f'<rect x="{x}" y="80" width="{wd - 10}" height="250" rx="14" fill="{col}" fill-opacity="0.05" '
                     f'stroke="{col}" stroke-opacity="0.5" stroke-dasharray="6 5"/>')
        parts.append(text(x + (wd - 10) / 2, 102, t, 12, col, weight="bold"))
    parts.append(f'<rect x="150" y="153" width="305" height="24" rx="12" fill="{YELLOW}" fill-opacity="0.18" '
                 f'stroke="{YELLOW}" stroke-width="2"/>')
    parts.append(f'<line x1="160" y1="165" x2="700" y2="165" stroke="{GREEN}" stroke-width="3" stroke-dasharray="10 6"/>')
    parts.append(arrow(640, 165, 722, 165, GREEN, wdt=3))
    parts.append(label(300, 143, "hop 1: SSH to jump-host", YELLOW, 11, weight="bold"))
    parts.append(label(590, 143, "your session, forwarded", GREEN, 11, weight="bold"))
    hosts = ((160, "Your laptop", "ssh internal-svc", BLUE), (450, "jump-host", "ProxyJump jump-host", YELLOW),
             (730, "internal-svc", "192.168.1.50", GREEN))
    for x, t, sub, col in hosts:
        parts.append(f'<line x1="{x}" y1="178" x2="{x}" y2="222" stroke="{col}" stroke-width="2"/>')
        parts.append(f'<circle cx="{x}" cy="165" r="6" fill="{col}"/>')
        parts += box3d(x - 55, 268, 100, 30, 40, shade(col, -0.45))
        parts.append(text(x, 292, t, 13, TEXT, weight="bold"))
        parts.append(code(x, 311, sub, col, 11))
    parts.append(text(450, 362, "The session to internal-svc rides inside hop 1 and is encrypted end to end:", 12, TEXT))
    parts.append(text(450, 380, "the jump host forwards the bytes but cannot read them.", 12, TEXT))
    return svg(w, h, "\n".join(parts),
               "ProxyJump across three networks. From your laptop, ssh internal-svc first opens an SSH connection to "
               "jump-host, the one machine reachable from outside. The session to internal-svc, 192.168.1.50 on the "
               "private subnet, rides inside that first connection and is encrypted end to end: the jump host forwards "
               "the bytes but cannot read them.")


# terminal_diagnostics.md ----------------------------------------------------------------------------------------
def first_60():
    w, h = 900, 570
    parts = frame(w, h, "System feels slow: each check rules out one resource before the next")
    parts.append(card(70, 82, 170, 46, RED, 0.15))
    parts.append(text(155, 110, "System feels slow", 13, RED, weight="bold"))
    checks = (("Load average above", "CPU core count?", "CPU-bound", "htop, sort by CPU", RED),
              ("'available' memory", "actually low?", "Memory-bound", "free -h", PURPLE),
              ("Disk near", "100% full?", "Disk-bound", "df -h / du -sh", BLUE))
    parts.append(arrow(155, 130, 155, 144, AMBER))
    for i, (q1, q2, verdict, tool, col) in enumerate(checks):
        y = 190 + i * 110
        parts.append(f'<path d="M155,{y - 44} L270,{y} L155,{y + 44} L40,{y} Z" fill="{shade(YELLOW, -0.6)}" '
                     f'stroke="{YELLOW}" stroke-width="2"/>')
        parts.append(text(155, y - 4, q1, 11, YELLOW, weight="bold"))
        parts.append(text(155, y + 12, q2, 11, YELLOW, weight="bold"))
        parts.append(arrow(272, y, 520, y, col, wdt=2.5))
        parts.append(label(395, y - 8, "yes", col, 12, weight="bold"))
        parts.append(card(525, y - 28, 330, 56, col, 0.15))
        parts.append(text(545, y - 4, verdict, 14, col, "start", weight="bold"))
        parts.append(code(545, y + 16, tool, TEXT, 12, "start"))
        parts.append(arrow(155, y + 46, 155, y + 62, GREY, wdt=2))
        parts.append(text(168, y + 60, "no", 11, MUTED, "start", weight="bold"))
    parts.append(card(60, 480, 190, 50, TEAL, 0.15))
    parts.append(text(155, 501, "Check the network", 12, TEAL, weight="bold"))
    parts.append(code(155, 519, "ss -tulpn", TEXT, 11))
    return svg(w, h, "\n".join(parts),
               "The first 60 seconds when a system feels slow, as a cascade. Is the load average above the CPU core "
               "count? Yes: CPU-bound, use htop sorted by CPU. No: is available memory actually low? Yes: memory-bound, "
               "use free -h. No: is the disk near 100% full? Yes: disk-bound, use df -h and du -sh. No: check the "
               "network with ss -tulpn.")


# vim_survival_mode.md -------------------------------------------------------------------------------------------
def vim_modes():
    w, h = 900, 440
    parts = frame(w, h, "Vim is modal: every mode is one key away from Normal, and Esc always goes home")
    cx, cy = 450, 250
    parts.append(f'<circle cx="{cx}" cy="{cy}" r="95" fill="url(#glow)"/>')
    parts += node(cx, cy, 52, BLUE)
    parts.append(text(cx, cy - 4, "Normal", 15, TEXT, weight="bold"))
    parts.append(text(cx, cy + 14, "move, delete, copy", 10, TEXT))
    modes = ((160, 250, "Insert", "type text", "i", "Esc", GREEN),
             (740, 250, "Command", ":w  :q  :wq  :q!", ":", "Enter / Esc", YELLOW),
             (450, 395, "Visual", "select text", "v", "Esc", PURPLE))
    for x, y, name, what, enter, leave, col in modes:
        parts.append(card(x - 95, y - 30, 190, 60, col, 0.15))
        parts.append(text(x, y - 6, name, 14, col, weight="bold"))
        parts.append(code(x, y + 14, what, TEXT, 11) if name == "Command" else text(x, y + 14, what, 11, MUTED, italic=True))
        if y == cy:
            s = 1 if x > cx else -1
            x0, x1 = cx + s * 56, x - s * 98
            parts.append(curve(f"M{x0},{cy - 14} C{(x0 + x1) / 2},{cy - 60} {(x0 + x1) / 2},{cy - 60} {x1},{cy - 14}", col, wdt=2.5))
            parts.append(curve(f"M{x1},{cy + 14} C{(x0 + x1) / 2},{cy + 60} {(x0 + x1) / 2},{cy + 60} {x0},{cy + 14}", GREY, wdt=2.5))
            parts.append(code((x0 + x1) / 2, cy - 52, enter, col, 15, weight="bold"))
            parts.append(code((x0 + x1) / 2, cy + 64, leave, MUTED, 12, weight="bold"))
        else:
            parts.append(arrow(cx - 14, cy + 56, cx - 14, y - 34, col, wdt=2.5))
            parts.append(arrow(cx + 14, y - 34, cx + 14, cy + 56, GREY, wdt=2.5))
            parts.append(code(cx - 26, cy + 80, enter, col, 15, "end", weight="bold"))
            parts.append(code(cx + 26, cy + 80, leave, MUTED, 12, "start", weight="bold"))
    parts.append(text(cx, 96, "Lost? Press Esc, then you are in Normal mode.", 12, MUTED, italic=True))
    return svg(w, h, "\n".join(parts),
               "Vim's modes around Normal mode, where you move, delete and copy. Press i to enter Insert mode and type "
               "text; press : to enter Command mode for :w, :q, :wq and :q!; press v to enter Visual mode and select "
               "text. Esc returns to Normal from each, and Enter also leaves Command mode. Lost? Press Esc, then you "
               "are in Normal mode.")


# git_workflows.md -----------------------------------------------------------------------------------------------
def feature_branch():
    w, h = 900, 380
    parts = frame(w, h, "Feature branch workflow for infrastructure: nothing reaches production unreviewed")
    parts.append(f'<line x1="60" y1="130" x2="700" y2="130" stroke="{BLUE}" stroke-width="5" stroke-linecap="round"/>')
    parts.append(text(60, 112, "main", 13, BLUE, "start", weight="bold"))
    parts.append(curve("M140,130 C180,130 180,250 230,250 L520,250 C570,250 570,130 610,130", PURPLE, wdt=4, head=False))
    parts.append(code(150, 205, "git checkout -b", PURPLE, 11, "end"))
    parts.append(code(240, 278, "feature/fix-lb-rule", PURPLE, 12, "start", weight="bold"))
    parts += node(140, 130, 12, BLUE)
    for x in (270, 340, 410):
        parts += node(x, 250, 11, PURPLE)
    parts.append(code(340, 230, "git commit", TEXT, 11))
    parts.append(card(440, 225, 120, 50, YELLOW, 0.2))
    parts.append(text(500, 246, "PR + plan", 12, YELLOW, weight="bold"))
    parts.append(text(500, 264, "peer review", 11, MUTED, italic=True))
    parts.append(label(600, 200, "approve", GREEN, 12, "start", weight="bold"))
    parts += node(610, 130, 13, GREEN)
    parts.append(text(610, 112, "merge", 12, GREEN, weight="bold"))
    parts.append(arrow(700, 130, 770, 130, GREEN, wdt=3))
    parts.append(code(735, 118, "CD / apply", GREEN, 11))
    parts.append(f'<circle cx="815" cy="130" r="40" fill="url(#glow)"/>')
    parts += node(815, 130, 30, GREEN)
    parts.append(text(815, 186, "Production", 13, GREEN, weight="bold"))
    parts.append(text(450, 330, "The plan is reviewed in the PR; only a merge to main can apply it.", 12, TEXT))
    return svg(w, h, "\n".join(parts),
               "The feature branch workflow for infrastructure. A branch, feature/fix-lb-rule, is created from main "
               "with git checkout -b and collects commits. A pull request shows the plan for peer review; on approval "
               "it merges to main, and CD applies it to production. The plan is reviewed in the PR; only a merge to "
               "main can apply it.")


# multiple_ai_clis_tmux.md ---------------------------------------------------------------------------------------
def cross_check():
    w, h = 900, 400
    parts = frame(w, h, "Two panes, two models: you carry each answer to the other for review")
    parts.append(f'<circle cx="450" cy="240" r="70" fill="url(#glow)"/>')
    parts.append(f'<circle cx="450" cy="240" r="32" fill="url(#vball)"/>')
    parts.append(text(450, 300, "You", 13, AMBER_LIGHT, weight="bold"))
    for x, t, col in ((150, "Pane 1: Model A", BLUE), (750, "Pane 2: Model B", PURPLE)):
        parts.append(f'<rect x="{x - 110}" y="160" width="220" height="150" rx="8" fill="#11151c" stroke="{col}" '
                     f'stroke-width="2"/>')
        parts.append(f'<rect x="{x - 110}" y="160" width="220" height="28" rx="8" fill="{shade(col, -0.4)}"/>')
        parts.append(text(x, 180, t, 12, TEXT, weight="bold"))
    steps = (("M412,222 C340,180 300,200 262,205", "1 · describe the problem", 330, 150, BLUE, "middle"),
             ("M262,275 C300,290 360,290 412,260", "2 · proposed diagnosis", 330, 305, BLUE, "middle"),
             ("M488,222 C560,180 600,200 638,205", "3 · paste it: what do you think?", 540, 150, PURPLE, "middle"),
             ("M638,275 C600,290 540,290 488,260", "4 · agrees, disagrees, or adds a gap", 570, 322, PURPLE, "middle"))
    for d, lab, lx, ly, col, anc in steps:
        parts.append(curve(d, col, wdt=2.5))
        parts.append(label(lx, ly, lab, col, 11, anc, weight="bold"))
    parts.append(text(450, 360, "Where the models disagree is where to look first.", 12, MUTED, italic=True))
    return svg(w, h, "\n".join(parts),
               "Cross-checking with two AI command-line tools in tmux panes. 1, you describe the problem to Model A in "
               "pane 1; 2, it returns a proposed diagnosis; 3, you paste that answer into pane 2 and ask Model B what "
               "it thinks; 4, Model B agrees, disagrees, or adds a gap. Where the models disagree is where to look "
               "first.")


# fzf_advanced.md ------------------------------------------------------------------------------------------------
def one_filter():
    w, h = 900, 400
    parts = frame(w, h, "One fuzzy filter in front of any list, feeding any action")
    ins = (("File names", BLUE), ("Process list", RED), ("Git branches", PURPLE), ("Pod names", TEAL))
    outs = (("Open in editor", BLUE), ("Kill selected", RED), ("Checkout branch", PURPLE), ("Tail logs", TEAL))
    cx, cy = 450, 235
    for i, ((a, col), (b, _)) in enumerate(zip(ins, outs)):
        y = 115 + i * 78
        parts.append(card(50, y - 22, 190, 44, col, 0.15))
        parts.append(text(145, y + 5, a, 13, TEXT, weight="bold"))
        parts.append(curve(f"M242,{y} C330,{y} 330,{cy} 392,{cy}", col, wdt=2.5))
        parts.append(card(660, y - 22, 190, 44, col, 0.15))
        parts.append(text(755, y + 5, b, 13, TEXT, weight="bold"))
        parts.append(curve(f"M508,{cy} C570,{cy} 570,{y} 656,{y}", col, wdt=2.5))
    parts.append(f'<circle cx="{cx}" cy="{cy}" r="80" fill="url(#glow)"/>')
    parts += node(cx, cy, 52, AMBER)
    parts.append(code(cx, cy + 6, "fzf", "#1a202c", 20, weight="bold"))
    parts.append(text(cx, cy + 78, "type a few letters, pick", 11, MUTED, italic=True))
    parts.append(text(145, 380, "any list on stdin", 11, MUTED, italic=True))
    parts.append(text(755, 380, "the selection, piped onward", 11, MUTED, italic=True))
    return svg(w, h + 10, "\n".join(parts),
               "fzf as a hub. Any list on standard input, such as file names, the process list, git branches or pod "
               "names, flows into one fuzzy filter: type a few letters and pick. The selection is piped onward to an "
               "action: open in editor, kill the selected process, check out the branch, or tail the pod's logs.")


# regex_for_sres.md ----------------------------------------------------------------------------------------------
def regex_tool():
    h = 320
    parts = frame(900, h, "Which regex tool? It depends on what you do with the match")
    chooser(parts, 40, None, "What are you\ndoing?",
            (("finding lines", "grep -E 'pattern'", "print every matching line", GREEN),
             ("transforming text", "sed -E 's/pattern/replacement/'", "rewrite each match", BLUE),
             ("extracting one piece", "capture groups: ( )", "keep just the part you need", PURPLE)),
            qw=200, tx=480, tw=380, top=85, gap=78)
    return svg(900, h, "\n".join(parts),
               "Choosing a regex tool by task. Finding lines: grep -E with a pattern prints every matching line. "
               "Transforming text: sed -E with s/pattern/replacement/ rewrites each match. Extracting one piece: "
               "capture groups, written with parentheses, keep just the part you need.")


# jq_parsing_json.md ---------------------------------------------------------------------------------------------
def jq_filter():
    w, h = 900, 380
    parts = frame(w, h, "jq: JSON in, one filter, the result out")
    parts.append(card(40, 90, 270, 220, BLUE, 0.1))
    parts.append(text(175, 114, "JSON input", 13, BLUE, weight="bold"))
    parts.append(text(175, 131, "from an API, a file, or a pipe", 10, MUTED, italic=True))
    src = ('{"items": [', '  {"name": "web-1",', '   "status": "Running"},', '  {"name": "web-2",',
           '   "status": "Pending"}', "]}")
    for k, ln in enumerate(src):
        parts.append(code(58, 160 + k * 22, ln, TEXT, 11, "start"))
    parts.append(arrow(312, 200, 368, 200, AMBER, wdt=3))
    parts.append(f'<circle cx="450" cy="200" r="70" fill="url(#glow)"/>')
    parts.append(card(372, 165, 156, 70, AMBER, 0.2))
    parts.append(code(450, 196, ".items[].name", AMBER_LIGHT, 14, weight="bold"))
    parts.append(text(450, 218, "the filter", 11, MUTED, italic=True))
    parts.append(arrow(530, 200, 586, 200, AMBER, wdt=3))
    parts.append(card(590, 140, 270, 120, GREEN, 0.1))
    parts.append(text(725, 164, "Output", 13, GREEN, weight="bold"))
    parts.append(code(725, 196, '"web-1"', TEXT, 12))
    parts.append(code(725, 218, '"web-2"', TEXT, 12))
    parts.append(text(725, 244, "add -r for raw text", 10, MUTED, italic=True))
    parts.append(text(450, 345, "Sample data is illustrative. .items[] streams each element; .name picks a field from each.",
                      11, MUTED, italic=True))
    return svg(w, h, "\n".join(parts),
               "jq in three parts, with illustrative data. The JSON input, from an API, a file or a pipe, holds an "
               "items array of two objects, web-1 Running and web-2 Pending. The filter .items[].name streams each "
               "element and picks its name field. The output is \"web-1\" and \"web-2\"; add -r for raw text.")


# github_cli.md --------------------------------------------------------------------------------------------------
def gh_loop():
    w, h = 900, 280
    parts = frame(w, h, "Four commands, one loop, no browser tab")
    st = (("gh auth login", "once per machine", GREY), ("gh pr create", "open the pull request", BLUE),
          ("gh run watch", "follow CI live", YELLOW), ("gh pr merge", "ship it", GREEN))
    xs = [130 + i * 213 for i in range(4)]
    parts.append(f'<line x1="{xs[0]}" y1="140" x2="{xs[-1]}" y2="140" stroke="{AMBER}" stroke-width="6" '
                 f'stroke-linecap="round" stroke-opacity="0.7"/>')
    for (c, note, col), x in zip(st, xs):
        parts += node(x, 140, 20, col)
        parts.append(code(x, 190, c, TEXT, 13, weight="bold"))
        parts.append(text(x, 210, note, 11, MUTED, italic=True))
    parts.append(curve(f"M{xs[3]},118 C{xs[3]},80 {xs[1]},80 {xs[1]},116", GREEN, dash="6 5", wdt=2))
    parts.append(label((xs[1] + xs[3]) / 2, 90, "next change", GREEN, 11, italic=True))
    return svg(w, h, "\n".join(parts),
               "The GitHub CLI loop: gh auth login, once per machine; gh pr create to open the pull request; gh run "
               "watch to follow CI live; gh pr merge to ship it; then back to gh pr create for the next change.")


# yq_wrangling_yaml.md -------------------------------------------------------------------------------------------
def yq_merge():
    w, h = 900, 420
    parts = frame(w, h, "Base plus overlay: the overlay wins wherever both set a key")
    files = ((90, "base.yaml", ("replicas: 1", "image: app:1.4", "logLevel: info"), BLUE),
             (250, "overlay.yaml", ("replicas: 3", "logLevel: debug"), PURPLE))
    for y, name, lines, col in files:
        parts.append(card(40, y, 240, 40 + len(lines) * 22, col, 0.12))
        parts.append(code(60, y + 24, name, col, 13, "start", weight="bold"))
        for k, ln in enumerate(lines):
            parts.append(code(60, y + 50 + k * 22, ln, TEXT, 12, "start"))
        parts.append(curve(f"M282,{y + 40} C340,{y + 40} 330,220 372,220", col, wdt=2.5))
    parts.append(f'<circle cx="450" cy="220" r="80" fill="url(#glow)"/>')
    parts.append(card(375, 180, 150, 80, AMBER, 0.2))
    parts.append(code(450, 206, "eval-all", AMBER_LIGHT, 13, weight="bold"))
    parts.append(code(450, 228, "select(0) *", AMBER_LIGHT, 11))
    parts.append(code(450, 246, "select(1)", AMBER_LIGHT, 11))
    parts.append(arrow(527, 220, 586, 220, AMBER, wdt=3))
    parts.append(card(590, 150, 270, 140, GREEN, 0.12))
    parts.append(text(725, 174, "Merged config", 13, GREEN, weight="bold"))
    for k, (ln, src, col) in enumerate((("replicas: 3", "overlay", PURPLE), ("image: app:1.4", "base", BLUE),
                                        ("logLevel: debug", "overlay", PURPLE))):
        parts.append(code(610, 206 + k * 26, ln, TEXT, 12, "start"))
        parts.append(text(845, 206 + k * 26, src, 10, col, "end", italic=True))
    parts.append(text(450, 385, "File contents are illustrative. * merges deeply; on a conflict the right-hand file wins.",
                      11, MUTED, italic=True))
    return svg(w, h, "\n".join(parts),
               "Merging YAML with yq, with illustrative contents. base.yaml sets replicas: 1, image: app:1.4 and "
               "logLevel: info. overlay.yaml sets replicas: 3 and logLevel: debug. yq eval-all with select(0) * "
               "select(1) merges them into one config: replicas: 3 and logLevel: debug from the overlay, image: app:1.4 "
               "from the base. The * operator merges deeply, and on a conflict the right-hand file wins.")


# git_basics.md --------------------------------------------------------------------------------------------------
def three_states():
    w, h = 900, 420
    parts = frame(w, h, "Every change moves through three states")
    areas = ((70, "Modified", "working directory", "changes you made", YELLOW),
             (350, "Staged", "staging area", "ready to commit", BLUE),
             (630, "Committed", "repository", "saved in history", GREEN))
    for x, t, where, note, col in areas:
        parts += box3d(x, 250, 200, 50, 80, shade(col, -0.45))
        parts.append(text(x + 115, 206, t, 15, TEXT, weight="bold"))
        parts.append(text(x + 115, 226, where, 11, TEXT, italic=True))
        parts.append(text(x + 100, 282, note, 11, MUTED, italic=True))
    parts.append(arrow(275, 200, 345, 200, BLUE, wdt=3))
    parts.append(label(310, 188, "git add", BLUE, 12, weight="bold"))
    parts.append(arrow(555, 200, 625, 200, GREEN, wdt=3))
    parts.append(label(590, 188, "git commit", GREEN, 12, weight="bold"))
    parts.append(curve("M730,300 C730,360 170,360 170,300", GREY, dash="6 5", wdt=2.5))
    parts.append(label(450, 378, "git checkout: bring a committed version back into the working directory", MUTED, 11,
                       italic=True))
    return svg(w, h, "\n".join(parts),
               "The three states of a change in Git. Modified: changes you made in the working directory. git add moves "
               "them to Staged, in the staging area, ready to commit. git commit moves them to Committed, saved in the "
               "repository's history. git checkout brings a committed version back into the working directory.")


FIGURES = {
    "inspecting_http_traffic": {"layers.svg": http_layers},
    "tmux": {"nesting.svg": tmux_nesting},
    "git_collaboration": {"remote_loop.svg": remote_loop, "daily_cycle.svg": daily_cycle},
    "ssh_mastery": {"jump_host.svg": jump_host},
    "terminal_diagnostics": {"first_60_seconds.svg": first_60},
    "vim_survival_mode": {"modes.svg": vim_modes},
    "git_workflows": {"feature_branch.svg": feature_branch},
    "multiple_ai_clis_tmux": {"cross_check.svg": cross_check},
    "fzf_advanced": {"one_filter.svg": one_filter},
    "regex_for_sres": {"choose_tool.svg": regex_tool},
    "jq_parsing_json": {"filter.svg": jq_filter},
    "github_cli": {"loop.svg": gh_loop},
    "yq_wrangling_yaml": {"merge.svg": yq_merge},
    "git_basics": {"three_states.svg": three_states},
}

if __name__ == "__main__":
    for folder, figs in FIGURES.items():
        render_all(figs, IMG / folder)
