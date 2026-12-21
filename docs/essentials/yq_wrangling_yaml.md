---
date: "2026-08-05 10:00"
title: "yq: Wrangling YAML Configs"
description: "yq brings jq-style filters to YAML: audit Kubernetes manifests, merge config overlays, and edit indentation-sensitive files safely in place."
---

# YQ: Wrangling YAML Configs

<!-- PATHWAY_ROADMAP:START -->
<div class="pathway-pills" markdown>
:material-map-marker-path: <span class="pathway-pills__label">Part of a pathway:</span> [Debugging With Nothing But a Terminal](https://bradpenney.io/pathways/nothing-but-a-terminal){: .pathway-pill }
</div>

??? abstract ":material-map-legend: Consult the map"

    <div class="grid cards" markdown>

    -   :material-console: __Debugging With Nothing But a Terminal__ — step 11 of 19

        ---

        ← [Working with YAML](https://python.bradpenney.io/essentials/yaml/) · **you are here** · [Vim Survival Mode](https://tools.bradpenney.io/essentials/vim_survival_mode/) →

        [Start the pathway →](https://bradpenney.io/pathways/nothing-but-a-terminal)

    </div>
<!-- PATHWAY_ROADMAP:END -->

Platform configuration is mostly YAML: Kubernetes manifests, Ansible playbooks, GitHub Actions workflows, Compose files. YAML's meaning depends on indentation, so a `sed` edit that works on one file can silently restructure the next.

`yq` is a command-line YAML processor that applies [`jq`](jq_parsing_json.md)-style filters to YAML, editing the parsed structure instead of the text. This page covers mikefarah's `yq` v4 (verified with v4.55): installation, the quick-start patterns, common platform scenarios, in-place editing, and the two traps that make an in-place edit destroy a file.

## Installation

`yq` is a single Go binary; the package name is where the trouble starts:

=== ":material-linux: Linux"

    ```bash title="Install yq on Linux" linenums="1"
    # Fedora: packages mikefarah/yq
    sudo dnf install yq

    # Debian/Ubuntu: use snap or the release binary;
    # `apt install yq` installs a different tool (kislyuk/yq, see Common Pitfalls)
    sudo snap install yq

    # Or download the release binary
    sudo curl -fsSL -o /usr/local/bin/yq \
      https://github.com/mikefarah/yq/releases/latest/download/yq_linux_amd64
    sudo chmod +x /usr/local/bin/yq
    ```

=== ":material-apple: macOS"

    ```bash title="Install yq on macOS" linenums="1"
    brew install yq
    ```

=== ":material-microsoft-windows: Windows"

    ```bash title="Install yq on Windows" linenums="1"
    choco install yq
    # or
    scoop install yq
    ```

Verify the installation and confirm it's the [mikefarah/yq](https://github.com/mikefarah/yq) implementation (several unrelated tools share the name):

```bash title="Check yq Version" linenums="1"
yq --version
# Output: yq (https://github.com/mikefarah/yq/) version v4.x.x
```

## Quick Start: Get Productive in 5 Minutes

`yq` syntax deliberately mirrors `jq`, so the same filter shapes carry over:

```bash title="Common YQ Operations" linenums="1"
# Read a specific value from a K8s manifest
yq '.metadata.name' pod.yaml

# Update a value in-place
yq -i '.spec.replicas = 3' deployment.yaml

# Convert YAML to JSON (for piping to jq)
yq -o=json '.' config.yaml

# Merge two YAML files
yq eval-all 'select(fileIndex == 0) * select(fileIndex == 1)' base.yaml overlay.yaml
```

![Reading a Deployment's replica count with yq, editing it in place with -i, then reading it back to confirm the change stuck](../images/terminal/yq_edit_inplace.gif)

The merge is the pattern worth internalizing: a base config and an environment-specific overlay combine into one result, the same shape whether two files are reconciled by hand or by a tool such as Kustomize:

<figure markdown>
![Merging YAML with yq, with illustrative contents. base.yaml sets replicas: 1, image: app:1.4 and logLevel: info. overlay.yaml sets replicas: 3 and logLevel: debug. yq eval-all with select(0) * select(1) merges them into one config: replicas: 3 and logLevel: debug from the overlay, image: app:1.4 from the base. The * operator merges deeply, and on a conflict the right-hand file wins.](../images/yq_wrangling_yaml/merge.svg){ width="900" }
<figcaption>Keys only the base sets survive; keys both set take the overlay value.</figcaption>
</figure>

## Why YQ Matters for Platform Work

YAML carries most Infrastructure as Code (IaC), and one wrong indentation can break a deployment. `yq` treats YAML as structured data rather than text, so a query or edit addresses a key, not a line. Comments and key order survive an edit (spacing before a comment may be normalized).

### Common Scenarios

Three tasks show the range:

=== ":material-kubernetes: K8s Manifest Auditing"

    Find every container in a Deployment, init containers included, that has no resource limits:

    ```bash title="Audit Resource Limits" linenums="1"
    yq '.spec.template.spec | (.initContainers[], .containers[]) | select(.resources.limits == null) | .name' deployment.yaml
    ```

    Testing `.resources.limits` rather than `has("resources")` also catches the common `resources: {}`, which has the key and sets nothing.

=== ":material-github: CI/CD Pipeline Updates"

    Update the image tag in the build step of every GitHub Actions workflow:

    ```bash title="Update Image Tag" linenums="1"
    for f in .github/workflows/*.yml; do  # (1)!
      yq -i '(.jobs.build.steps[] | select(.uses == "docker/build-push-action*") | .with.tags) = "v2.1.0"' "$f"  # (2)!
    done
    ```

    1. One `yq -i` per file. Given several files, `yq -i` writes the combined result into the *first* file and leaves the others untouched.
    2. The parentheses matter: they make the whole path the left side of `=`, so `yq` updates that node and writes back the full document. Without them, `-i` replaces the file with just the selected step. `==` in `yq` treats `*` as a wildcard, so this matches any version of the action.

=== ":material-sync: Config Transformation"

    Extract values from a legacy config and reshape them for a new system (keys in a `yq` object literal must be quoted, unlike `jq`):

    ```bash title="Extract and Format" linenums="1"
    yq '.database | {"host": .addr, "port": .port}' old-config.yaml
    ```

## Core Functionality

Three behaviors cover most day-to-day use:

<div class="grid cards" markdown>

-   :material-pencil: **In-place Editing (`-i`)**

    ---

    **Why it matters:** It modifies files directly, without temporary files or redirects.

    ``` bash title="Update Config" linenums="1"
    yq -i '.debug = true' config.yaml
    ```

    **Key insight:** Run the filter *without* `-i` first and read the full output: if it shows only a fragment, `-i` would have written only that fragment. Then edit the Git-tracked manifest, commit, and let the pipeline or reconciler apply it; piping straight into `kubectl apply` skips the review and audit trail Git exists to give.

-   :material-file-tree: **Multi-document Handling**

    ---

    **Why it matters:** Kubernetes files often contain multiple documents separated by `---`.

    ``` bash title="Read All Documents" linenums="1"
    yq '.kind' multi.yaml
    ```

    **Key insight:** `yq` runs the filter against each document in turn and keeps the `---` separators in its output; `select(.kind == "Service")` picks out documents by type.

-   :material-swap-horizontal: **Format Conversion (`-o`)**

    ---

    **Why it matters:** Some tools only accept JSON.

    ``` bash title="YAML to JSON" linenums="1"
    yq -o=json '.' service.yaml
    ```

    **Key insight:** `-o` also writes XML, TOML, CSV and properties; `-p` sets the input format.

</div>

## Common Pitfalls

Three mistakes account for most `yq` surprises:

<div class="grid cards" markdown>

-   :material-alert-circle: **Two Different Tools Share This Name**

    ---

    `mikefarah/yq` (what this article covers) and `kislyuk/yq` (a Python wrapper that converts YAML to JSON and pipes it through the real `jq`, and what Debian and Ubuntu install as `yq`) use different syntax and flags. A command that works in one fails with a cryptic error in the other, so check which is installed.

    ```bash title="Confirm Which yq You Have" linenums="1"
    yq --version
    # yq (https://github.com/mikefarah/yq/) version v4.x.x   ✅ this article
    # yq 3.x.x                                                ❌ kislyuk/yq, different syntax
    ```

-   :material-alert-circle: **Forgetting `-i` Means Nothing Is Saved**

    ---

    Without `-i`, `yq` prints the modified document to the terminal and leaves the file on disk untouched, which is easy to mistake for "the edit didn't work."

    ```bash title="Wrong - Prints to Screen, File Unchanged" linenums="1"
    yq '.spec.replicas = 3' deployment.yaml   # ❌ stdout only, file untouched
    ```

    ```bash title="Correct - Writes Back to the File" linenums="1"
    yq -i '.spec.replicas = 3' deployment.yaml   # ✅ saved in place
    ```

-   :material-alert-circle: **Same Shell-Quoting Trap as `jq`**

    ---

    `yq` filters starting with `.` and containing `[]` are just as vulnerable to shell glob expansion as [`jq`'s are](jq_parsing_json.md#common-pitfalls). Always quote:

    ```bash title="Always Quote the Filter" linenums="1"
    yq '.spec.template.spec.containers[]' deployment.yaml   # ✅ quoted
    ```

</div>

## Practice Problems

??? question "Practice Problem 1: Navigating Lists"

    Given a file containing `{"items": [{"name": "a", "val": 1}, {"name": "b", "val": 2}]}` (JSON is valid YAML, so `yq` reads it as is), how do you get the value (`val`) for the item named "b"?

    ??? tip "Solution"

        ```bash title="Select a Field from a Matching List Item" linenums="1"
        yq '.items[] | select(.name == "b") | .val' file.yaml
        ```

        This iterates through the list, filters for the specific name, and then selects the desired field.

??? question "Practice Problem 2: Adding a Field"

    How would you add a `labels` object with `app: my-app` to the `metadata` of a YAML file, and save it?

    ??? tip "Solution"

        ```bash title="Add a Nested Field, Creating Parents as Needed" linenums="1"
        yq -i '.metadata.labels.app = "my-app"' file.yaml
        ```

        `yq` creates the missing parent object (`labels`) automatically. Run it without `-i` first to preview the result.

## Key Takeaways

| Feature | Command/Filter |
|:--------|:---------------|
| **Read** | `yq '.path.to.key' file.yaml` |
| **Write** | `yq -i '.key = "value"' file.yaml` |
| **Filter** | `select(.key == "match")` |
| **Convert** | `-o=json` (to JSON), `-o=xml` (to XML) |
| **Delete** | `del(.key.to.remove)` |
| **Update in a pipeline** | Parenthesize the whole path before `=`, or `-i` keeps only the fragment |
| **Many files** | Loop, one `yq -i` per file |

## What's Next

- **[Vim Survival Mode: The Bare Essentials](vim_survival_mode.md)** — the editor present on almost every server, for the YAML edits a filter can't express.

## Further Reading

### Official Documentation

- [YQ Documentation](https://mikefarah.gitbook.io/yq/) - The full operator reference for mikefarah's `yq`.
- [YQ GitHub Repository](https://github.com/mikefarah/yq) - Source code and community discussions.

### Related Tools & Alternatives

- [jq](https://jqlang.org/) - The JSON processor that inspired `yq`.
- [yamllint](https://yamllint.readthedocs.io/) - For validating YAML syntax and style.

### Deep Dives

- [YAML Specification](https://yaml.org/spec/1.2.2/) - For when you really need to understand why your indentation is broken.
- [How Parsers Work](https://cs.bradpenney.io/efficiency/how_parsers_work/) - The lexing-then-parsing pipeline underneath every `yq` call.
