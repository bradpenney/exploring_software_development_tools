---
date: "2026-08-05 09:30"
title: "Regular Expressions for SREs: The Survival Syntax"
description: "Six regex characters cover most log searches: find versions and status codes, exclude noise, and rewrite text with grep, sed, and capture groups."
---

# Regular Expressions for SREs

<!-- PATHWAY_ROADMAP:START -->
<div class="pathway-pills" markdown>
:material-map-marker-path: <span class="pathway-pills__label">Part of a pathway:</span> [Debugging With Nothing But a Terminal](https://bradpenney.io/pathways/nothing-but-a-terminal){: .pathway-pill }
</div>

??? abstract ":material-map-legend: Consult the map"

    <div class="grid cards" markdown>

    -   :material-console: __Debugging With Nothing But a Terminal__ — step 5 of 20

        ---

        ← [`grep`](https://linux.bradpenney.io/essentials/grep/) · **you are here** · [Regular Expressions: The Formal Model](https://cs.bradpenney.io/efficiency/regular_expressions/) →

        [Start the pathway →](https://bradpenney.io/pathways/nothing-but-a-terminal)

    </div>
<!-- PATHWAY_ROADMAP:END -->

Incident work on a log file usually comes down to a pattern: every line with a version number, every `5xx` response, every "ERROR" that isn't a `404`. Searching for fixed strings can't express those; a **regular expression** (regex) can.

A regex is a small language for describing text patterns, shared (with dialect differences) by `grep`, `sed`, `awk`, ripgrep, and every mainstream programming language. This page covers the six characters that do most of the work, the tool to reach for by task, common log searches, capture groups for rewriting text, and the dialect trap that makes a working pattern silently fail in another tool.

## Quick Start: The "Survival" Syntax

These six characters handle most everyday log searching, and behave the same in every tool:

| Character | Meaning | Example |
|:----------|:--------|:--------|
| `.` | Any single character | `a.c` matches `abc`, `a1c` |
| `*` | Zero or more of previous | `ab*` matches `a`, `ab`, `abbb` |
| `^` | Start of the line | `^Error` matches lines starting with "Error" |
| `$` | End of the line | `done$` matches lines ending with "done" |
| `[ ]` | Any character in brackets | `[0-9]` matches any digit |
| `\` | Escape (treat next literally) | `\.` matches a literal dot |

Which tool you reach for depends on what you're actually trying to do with the match:

<figure markdown>
![Choosing a regex tool by task. Finding lines: grep -E with a pattern prints every matching line. Transforming text: sed -E with s/pattern/replacement/ rewrites each match. Extracting one piece: capture groups, written with parentheses, keep just the part you need.](../images/regex_for_sres/choose_tool.svg){ width="900" }
<figcaption>The task picks the tool; the pattern syntax is shared.</figcaption>
</figure>

## Why Regex Matters for Platform Work

Logs, configuration files, and command output are all text, and most of an investigation is filtering that text down to the lines that matter. A pattern does that in one pass, and the same pattern works in a pipeline, a script, or an alert rule.

### Common Scenarios

Each scenario uses the six characters plus `-E` for extended syntax:

=== ":material-tag-outline: Finding Version Strings"

    A deploy went out with a bad release tag, and the task is every log line that mentions a version number:

    ```bash title="Find Version Strings" linenums="1"
    grep -E "v[0-9]+\.[0-9]+\.[0-9]+" deploy.log
    ```

    `[0-9]` matches the digits, `+` (one or more, available with `-E`) allows multi-digit numbers, and `\.` matches the literal dots between them (escaped so they don't match "any character").

=== ":material-swap-horizontal: Cleaning Data with sed"

    Transforming a list of `host:port` into just `host`:

    ```bash title="Extract Host" linenums="1"
    echo "prod-db:5432" | sed 's/:.*//'
    ```

    `sed`'s `s/pattern/replacement/` command replaces the first match on each line; here `:.*` matches the colon and everything after it, and the replacement is empty.

=== ":material-filter: Complex Filtering"

    Find requests that returned a status between 500 and 599 in an access log in the common "combined" format (`... "GET /api HTTP/1.1" 502 157 ...`):

    ```bash title="Find Server Errors" linenums="1"
    grep -E '" 5[0-9]{2} ' access.log
    ```

    The status follows the closing quote of the request, so anchoring on `" ` and a trailing space avoids matching a `5xx`-looking number elsewhere in the line, and works for any HTTP version. `{2}` means exactly two of the previous.

=== ":material-filter-remove: Excluding Noise"

    Find every "ERROR" line except the `404`s:

    ```bash title="Errors Without 404s" linenums="1"
    grep 'ERROR' app.log | grep -v '404'
    ```

    `-v` inverts a match. Basic regex has no "and not" operator, so piping one `grep` into a second `grep -v` is the standard way to exclude.

## The Power of Capture Groups

Capture groups `( )` remember the text matched inside them, so the replacement can reuse it in a new order:

```bash title="Reformatting Dates" linenums="1"
# Change DD-MM-YYYY to YYYY-MM-DD
echo "31-12-2023" | sed -E 's/([0-9]{2})-([0-9]{2})-([0-9]{4})/\3-\2-\1/'
```

![Running the sed command above, transforming 31-12-2023 into 2023-12-31 using capture groups](../images/terminal/sed_capture_groups.gif)

The `\1`, `\2`, and `\3` refer to the text matched inside the first, second, and third sets of parentheses.

## Dialects: Why a Working Pattern Fails Elsewhere

Regex syntax comes in three common dialects, and a pattern copied between tools can fail without any error:

- **Basic (BRE):** plain `grep` and `sed`. `+`, `?`, `|`, `{ }` and `( )` are literal unless backslashed (`\|`, `\(`), a form GNU supports and POSIX doesn't define.
- **Extended (ERE):** `grep -E` and `sed -E`. `+ ? | { } ( )` work unescaped. POSIX ERE has no `\d`: GNU `grep -E '\d'` prints `warning: stray \ before d` and matches a literal `d`, and `sed -E` silently treats it the same way. Write `[0-9]`.
- **Perl-compatible (PCRE):** `grep -P`, ripgrep, Python, JavaScript, Go (close enough for these shorthands). `\d`, `\w`, `\s`, non-greedy `*?` and lookarounds work here.

`\w` (word character) and `\b` (word boundary) are GNU extensions: they work in GNU `grep` and `sed` on Linux, but not in every implementation. When a pattern must run everywhere, the bracket forms (`[0-9]`, `[[:alnum:]_]`) are the portable choice.

## Practice Problems

??? question "Practice Problem 1: Anchors"

    How do you search for the word `STOP` only when it appears at the **very beginning** of a line?

    ??? tip "Solution"

        ```bash title="Match STOP at Line Start" linenums="1"
        grep "^STOP" file.txt
        ```

        The `^` anchor ensures the match only happens if "STOP" is the first thing on the line.

??? question "Practice Problem 2: Wildcards"

    What does the regex `.*` match?

    ??? tip "Solution"

        It matches **any run of characters, including none**. `.` matches any character, and `*` means "zero or more of the previous." Together they match as much of the line as possible, which is why `:.*` in the `sed` example removes everything after the colon.

??? question "Practice Problem 3: Portable Digits"

    A teammate's pattern `grep -E 'id=\d+' app.log` returns lines like `id=dd`, and misses `id=42`. What's wrong, and what's the fix?

    ??? tip "Solution"

        `\d` is Perl-compatible syntax. GNU `grep -E` warns `stray \ before d` and treats it as a literal `d`, so the pattern matches "id=" followed by one or more `d` characters. Use the portable bracket form, `grep -E 'id=[0-9]+' app.log`, or switch to Perl-compatible mode with `grep -P 'id=\d+' app.log`.

## Key Takeaways

| Pattern | Match | Where it works |
|:--------|:------|:---------------|
| `+` | One or more of the previous | `-E`, PCRE (BRE: `\+` in GNU) |
| `?` | Zero or one of the previous (optional) | `-E`, PCRE (BRE: `\?` in GNU) |
| `{n}` | Exactly *n* of the previous | `-E`, PCRE (BRE: `\{n\}`) |
| `\|` / <code>&#124;</code> | OR: `grep 'ERROR\|CRITICAL'` or `grep -E 'ERROR`<code>&#124;</code>`CRITICAL'` | `\|` in GNU BRE; <code>&#124;</code> in `-E`, PCRE |
| `\d` | Any digit (shorthand for `[0-9]`) | PCRE only (`grep -P`, `rg`, Python) |
| `\w` | Word character (letters, digits, underscore) | PCRE, GNU `grep`/`sed` |
| `grep -v` | Lines that *don't* match | Every `grep` |

## What's Next

- **[Regular Expressions: The Formal Model (cs.bradpenney.io)](https://cs.bradpenney.io/efficiency/regular_expressions/)** — how regex engines work, why a regex can take down a production system, and why some patterns are formally impossible to write.
- **[Terminal Diagnostics: The SRE's Vital Signs](terminal_diagnostics.md)** — putting these patterns to work alongside `journalctl`, `ss`, and `strace`.

## Further Reading

### Official Documentation

- [GNU Grep Manual](https://www.gnu.org/software/grep/manual/) - How `grep` handles basic, extended, and Perl-compatible patterns.

### Interactive Tools

- [Regex101](https://regex101.com/) - Test a pattern against sample text with a step-by-step explanation; pick the flavor that matches your tool.

### Related Tools & Alternatives

- [ripgrep (rg)](https://github.com/BurntSushi/ripgrep) - A fast recursive search tool with a Perl-style regex syntax by default.
- [Perl-Compatible Regular Expressions (PCRE)](https://www.pcre.org/) - The library behind `grep -P` and the reference for the Perl-style dialect.

### Deep Dives

- [Regular Expressions: The Formal Model](https://cs.bradpenney.io/efficiency/regular_expressions/) - How regex engines work: backtracking, nondeterministic finite automata (NFAs), and why regular expression denial of service (ReDoS) is a property of the pattern.
- [Pipes and Redirection](https://linux.bradpenney.io/essentials/pipes_and_redirection/) - Why treating everything as text you can pipe between small tools is the Unix philosophy regex lives inside of.
