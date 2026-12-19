---
date: "2026-08-05 09:45"
title: "jq: Parsing API Responses and Logs"
description: "jq does for JSON what sed, awk, and grep do for text: filter API responses, Kubernetes output, and structured logs mid-incident without wrestling raw text."
---

# JQ: Parsing API Responses and Logs

<!-- PATHWAY_ROADMAP:START -->
<div class="pathway-pills" markdown>
:material-map-marker-path: <span class="pathway-pills__label">Part of a pathway:</span> [Debugging With Nothing But a Terminal](https://bradpenney.io/pathways/nothing-but-a-terminal){: .pathway-pill }
</div>

??? abstract ":material-map-legend: Consult the map"

    <div class="grid cards" markdown>

    -   :material-console: __Debugging With Nothing But a Terminal__ — step 9 of 20

        ---

        ← [How Parsers Work](https://cs.bradpenney.io/efficiency/how_parsers_work/) · **you are here** · [Working with YAML](https://python.bradpenney.io/essentials/yaml/) →

        [Start the pathway →](https://bradpenney.io/pathways/nothing-but-a-terminal)

    </div>
<!-- PATHWAY_ROADMAP:END -->

During an incident, `curl` against a failing endpoint often returns 500 lines of JSON with the one error message buried somewhere inside. Scrolling for it wastes the minutes that matter. **`jq` pulls out exactly the field needed.**

`jq` is a lightweight command-line JSON processor: `sed`, `awk`, and `grep`, designed for JSON. For site reliability engineers (SREs) and platform engineers it's the standard tool for parsing API responses, filtering structured logs, and transforming data in scripts. This page covers installation, the filter model, the three filters that do most of the work, common platform scenarios, and the pitfalls that trip people up.

## Installation

`jq` is a single binary, packaged everywhere:

=== ":material-linux: Linux"

    ```bash title="Install JQ on Linux" linenums="1"
    # Debian/Ubuntu
    sudo apt-get update && sudo apt-get install jq

    # RHEL/CentOS/Fedora
    sudo dnf install jq

    # Arch Linux
    sudo pacman -S jq
    ```

=== ":material-apple: macOS"

    ```bash title="Install JQ on macOS" linenums="1"
    # Using Homebrew
    brew install jq

    # Using MacPorts
    sudo port install jq
    ```

=== ":material-microsoft-windows: Windows"

    ```bash title="Install JQ on Windows" linenums="1"
    # Using Chocolatey
    choco install jq

    # Using Scoop
    scoop install jq

    # Or download a binary from https://jqlang.org/download/
    ```

Verify installation:

```bash title="Check JQ Version" linenums="1"
jq --version
# Output: jq-1.8.1 (or similar; examples here work on 1.6 and later)
```

## Quick Start: Get Productive in 5 Minutes

Four patterns cover most first uses of `jq`:

```bash title="Common JQ Operations" linenums="1"
# Pretty-print JSON
curl -s https://api.github.com/repos/jqlang/jq | jq '.'

# Extract a specific field
curl -s https://api.github.com/repos/jqlang/jq | jq '.description'

# Extract multiple fields into a new object
curl -s https://api.github.com/repos/jqlang/jq | jq '{name: .name, stars: .stargazers_count}'

# Filter an array
cat pods.json | jq '.items[] | select(.status.phase == "Running") | .metadata.name'
```

![Running curl piped into jq, pretty-printing a GitHub API response and then extracting just the name and star count](../images/terminal/jq_quickstart.gif)

## How JQ Works

`jq` operates on a stream of JSON entities. It takes an input, applies a **filter**, and sends the result to standard output.

<figure markdown>
![jq in three parts, with illustrative data. The JSON input, from an API, a file or a pipe, holds an items array of two objects, web-1 Running and web-2 Pending. The filter .items().name streams each element and picks its name field. The output is "web-1" and "web-2"; add -r for raw text.](../images/jq_parsing_json/filter.svg){ width="900" }
<figcaption>Input, filter, output: every jq command has this shape.</figcaption>
</figure>

Three filters cover most day-to-day `jq` use:

<div class="grid cards" markdown>

-   :material-filter: **The Identity Filter (`.`)**

    ---

    **Why it matters:** The simplest filter. It takes the input and outputs it exactly as is, but pretty-printed by default.

    ``` bash title="Pretty Print" linenums="1"
    echo '{"foo": "bar"}' | jq '.'
    ```

    **Key insight:** Use this as your "first pass" to understand the structure of unknown JSON.

-   :material-magnify: **Object Identifier (`.foo`)**

    ---

    **Why it matters:** Extracts the value associated with a key.

    ``` bash title="Extract Field" linenums="1"
    echo '{"status": "ok"}' | jq '.status'
    ```

    **Key insight:** You can chain these for nested data: `.metadata.name`.

-   :material-format-list-bulleted: **Array Iterator (`.[]`)**

    ---

    **Why it matters:** "Unpacks" an array, outputting each element individually.

    ``` bash title="Iterate Array" linenums="1"
    echo '[1, 2, 3]' | jq '.[]'
    ```

    **Key insight:** Essential for processing lists of pods, nodes, or log entries.

</div>

## Why JQ Matters for Platform Work

Most platform APIs speak JSON: Kubernetes (`-o json`), cloud CLIs, audit logs such as AWS CloudTrail, and most internal services. `jq` gives one filter language for all of them.

### Common Scenarios

The same filter patterns apply across sources:

=== ":material-kubernetes: Kubernetes Debugging"

    Extract all pod names and their statuses from a namespace:

    ```bash title="List Pod Statuses" linenums="1"
    kubectl get pods -o json | jq '.items[] | {name: .metadata.name, status: .status.phase}'
    ```

=== ":material-cloud: Cloud API Parsing"

    Find the Instance ID of all running EC2 instances with a specific tag:

    ```bash title="Filter AWS Instances" linenums="1"
    aws ec2 describe-instances --output json | jq '.Reservations[].Instances[] | select(.State.Name=="running") | .InstanceId'
    ```

=== ":material-text-box-search: Log Analysis"

    Parse structured logs (one JSON object per line) to find high-latency requests:

    ```bash title="Find Slow Requests" linenums="1"
    jq -c 'select(.latency_ms > 500) | {timestamp, path, latency: .latency_ms}' access.log
    ```

    `jq` reads a stream of JSON values, so a file of one object per line needs no special handling; `-c` prints each result on one line.

## Common Pitfalls

Three gotchas catch even regular `jq` users:

<div class="grid cards" markdown>

-   :material-alert-circle: **Forgetting to Quote the Filter**

    ---

    An unquoted filter is processed by the shell first: `[...]` is a glob pattern, `{...}` triggers brace expansion, `|` becomes a shell pipe, and spaces split the filter into separate arguments. Results vary by shell: zsh stops with `no matches found: .items[]`, while bash passes the pattern through only when no file happens to match. Single-quote the filter and the shell leaves it alone:

    ```bash title="Wrong - Shell Interprets the Filter" linenums="1"
    jq .items[] data.json  # ❌ [] is a glob pattern to the shell
    ```

    ```bash title="Correct - Always Quote" linenums="1"
    jq '.items[]' data.json  # ✅ Filter passed to jq correctly
    ```

-   :material-alert-circle: **Pipe Confusion**

    ---

    `jq` uses `|` for its own pipeline. Don't confuse it with shell pipes:

    ```bash title="JQ Pipe (Inside Filter)" linenums="1"
    jq '.items[] | select(.status == "active")' data.json
    ```

    ```bash title="Shell Pipe (Between Commands)" linenums="1"
    curl api.example.com | jq '.items[]'
    ```

-   :material-alert-circle: **Array vs Array Elements**

    ---

    `.items` returns the whole array. `.items[]` iterates elements:

    ```bash title="Understand the Difference" linenums="1"
    echo '{"items":[1,2,3]}' | jq '.items'    # [1,2,3]
    echo '{"items":[1,2,3]}' | jq '.items[]'  # 1\n2\n3
    ```

</div>

## Practice Problems

??? question "Practice Problem 1: Extracting from Arrays"

    Given the JSON `{"users": [{"id": 1, "name": "Alice"}, {"id": 2, "name": "Bob"}]}`, how would you extract just the names of all users?

    ??? tip "Solution"

        ```bash title="Extract Names from an Array of Objects" linenums="1"
        echo '{"users": [{"id": 1, "name": "Alice"}, {"id": 2, "name": "Bob"}]}' | jq '.users[].name'
        ```

        The `.users` part gets the array, `[]` iterates over its elements, and `.name` extracts the field from each element.

??? question "Practice Problem 2: Filtering"

    How would you filter a list of numbers `[10, 25, 5, 40]` to only show those greater than 20?

    ??? tip "Solution"

        ```bash title="Filter Numbers Greater Than 20" linenums="1"
        echo '[10, 25, 5, 40]' | jq '.[] | select(. > 20)'
        ```

        `select()` is a built-in function that keeps only the elements for which the expression inside is true.

## Key Takeaways

| Filter | Description |
|:-------|:------------|
| `.` | The identity filter (pretty-prints input) |
| `.foo` | Extract field "foo" from an object |
| `.[]` | Iterate over elements in an array |
| `select(condition)` | Keep only elements matching the condition |
| <code>&#124;</code> | Pipe the output of one filter into the next |
| `-r` / `-c` | Raw strings without quotes / one compact result per line |
| **Quote the filter** | Single quotes keep the shell from rewriting it |

## What's Next

- **[YQ: Wrangling YAML Configs](yq_wrangling_yaml.md)** — the same filter syntax, applied to Kubernetes manifests and other YAML.
- **[Working with YAML (python.bradpenney.io)](https://python.bradpenney.io/essentials/yaml/)** — the same JSON/YAML data model, from Python.

## Further Reading

### Official Documentation

- [JQ Manual](https://jqlang.org/manual/) - The reference for all filters and functions
- [JQ Playground](https://play.jqlang.org/) - Interactive online tool to test your `jq` filters
- [JQ Download](https://jqlang.org/download/) - Installation packages for all platforms

### Related Tools & Alternatives

- [yq](https://mikefarah.gitbook.io/yq/) - Like `jq` but for YAML
- [fx](https://github.com/antonmedv/fx) - Terminal JSON viewer and processor with interactive UI
- [jless](https://jless.io/) - Modern JSON viewer with vim-style navigation

### Deep Dives

- [JQ Cookbook](https://github.com/jqlang/jq/wiki/Cookbook) - Common patterns and recipes for complex transformations
- [How Parsers Work](https://cs.bradpenney.io/efficiency/how_parsers_work/) - The lexing-then-parsing pipeline underneath every `jq` call, and why a malformed manifest fails the same way everywhere
