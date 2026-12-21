---
date: "2026-08-05 11:15"
title: "Git Workflows for Infrastructure"
description: "A feature-branch workflow for infrastructure as code: review and CI before production, a protected main, safe reverts, and validating YAML after conflicts."
---

# Git Workflows for Infrastructure

<!-- PATHWAY_ROADMAP:START -->
<div class="pathway-pills" markdown>
:material-map-marker-path: <span class="pathway-pills__label">Part of a deep dive and a pathway:</span> [Git Essentials](../essentials/git/git_basics.md){: .pathway-pill } [Debugging With Nothing But a Terminal](https://bradpenney.io/pathways/nothing-but-a-terminal){: .pathway-pill }
</div>

??? abstract ":material-map-legend: Consult the map"

    <div class="grid cards two-col" markdown>

    -   :material-source-repository: __Git Essentials__ — step 3 of 3

        ---

        ← [Git Collaboration](../essentials/git/git_collaboration.md) · **you are here** · *(last step)* →

        [Start the deep dive →](../essentials/git/git_basics.md)

    -   :material-console: __Debugging With Nothing But a Terminal__ — step 18 of 19

        ---

        ← [Git Collaboration](https://tools.bradpenney.io/essentials/git/git_collaboration/) · **you are here** · [GitHub CLI (gh)](https://tools.bradpenney.io/efficiency/github_cli/) →

        [Start the pathway →](https://bradpenney.io/pathways/nothing-but-a-terminal)

    </div>
<!-- PATHWAY_ROADMAP:END -->

A change to a Kubernetes manifest sits on a feature branch while a colleague merges a change to the same file into `main`. The result is a merge conflict in a 500-line YAML file that, resolved carelessly, still parses and deploys the wrong thing. **A workflow decides whether that's caught in review or in production.**

On platform teams, Git coordinates changes to live environments, not just source code. This page covers the feature-branch workflow for infrastructure as code (IaC), the protections that make it enforceable rather than a convention, validating YAML after a conflict, and reverting safely under pressure. It assumes Git itself (commits, branches, remotes) is comfortable; [Git Basics](../essentials/git/git_basics.md) covers that, and [Git Collaboration](../essentials/git/git_collaboration.md) covers pulling, pushing and conflicts.

## The Feature Branch Workflow (IaC Edition)

Feature branches are a widely used pattern for infrastructure changes: every change gets peer review and automated testing (continuous integration, CI) before it reaches production. The main alternative, **trunk-based development**, has everyone commit small changes to `main` (or branches that live a day or less) behind strong automated checks; it suits teams with mature CI, and the review steps below apply to it too.

<figure markdown>
![The feature branch workflow for infrastructure. A branch, feature/fix-lb-rule, is created from main with git checkout -b and collects commits. A pull request shows the plan for peer review; on approval it merges to main, and CD applies it to production. The plan is reviewed in the PR; only a merge to main can apply it.](../images/git_workflows/feature_branch.svg){ width="900" }
<figcaption>Review happens on the branch; production changes only from main.</figcaption>
</figure>

## Quick Start: The 5-Step Workflow

Five steps take a change from an up-to-date `main` to a pull request:

1.  **Sync**: `git switch main && git pull --ff-only` (fast-forward only: local `main` never has commits of its own)
2.  **Branch**: `git switch -c feat/add-logging`
3.  **Work**: Make changes, `git add`, and `git commit -m "feat: add logging to api"`
4.  **Update**: `git fetch origin && git rebase origin/main` (replay the branch on the latest `main`)
5.  **Push**: `git push -u origin feat/add-logging` and open a pull request. After rebasing a branch that's already pushed, use `git push --force-with-lease`, which refuses if someone else pushed to it.

## Why Workflows Matter for Platform Work

A bad workflow in application development might delay a feature. In platform engineering, the same mistake can change a load balancer, a firewall rule, or a whole cluster at once, so the workflow is where changes get checked before they reach shared infrastructure.

### Common Scenarios

Three practices come up on every infrastructure team:

=== ":material-source-merge: Resolving YAML Conflicts"

    YAML is indentation-sensitive. When Git shows a conflict, it can be hard to see where the indentation broke, and a resolution can be valid YAML that means something different.

    - Use a visual merge tool or an editor's conflict resolution view.
    - `git diff --check` reports any conflict markers (`<<<<<<<`) left behind.
    - `yq '.' config.yaml > /dev/null` confirms the file still parses as YAML ([`yq`](../essentials/yq_wrangling_yaml.md) exits non-zero if not).
    - For Kubernetes manifests, a schema validator such as [`kubeconform`](https://github.com/yannh/kubeconform) catches a field indented under the wrong parent, which parses fine but isn't a valid resource.
    - Then read the resolved section in the diff: the checks prove it's well-formed, not that it's the intended change.

=== ":material-history: Linear History with Rebasing"

    Many platform teams prefer `rebase` over `merge` for updating feature branches. It keeps the history linear, which makes it easier to see when a specific infrastructure change was introduced.

    - `git fetch origin && git rebase origin/main` replays the branch's commits on top of the latest `main` (rebasing onto a local `main` that hasn't been pulled uses a stale base).
    - It avoids "Merge branch 'main' into feature" commits in the log.
    - Rebase only branches you own: rebasing rewrites commits, and a teammate building on the old ones has to recover by hand.

=== ":material-comment-check: Atomic Infrastructure Commits"

    Each commit should represent a single, logical change to the infrastructure.

    - **Bad**: `git commit -m "updated stuff"` (Changes firewall, DNS, and IAM in one go).
    - **Good**: `git commit -m "feat: add egress rule for database"` (focused, and easy to revert on its own).

## Core Workflow Patterns

Three habits separate a workflow that scales to a team from one that only works solo:

<div class="grid cards" markdown>

-   :material-source-pull: **Pull Request (PR) Culture**

    ---

    **Why it matters:** For infrastructure, the PR reviews the *effect* as well as the code. Including the `terraform plan` or `kustomize build` output shows reviewers what will change in production, not just the text diff.

    ```bash title="Include the Plan Output in the PR Body" linenums="1"
    terraform plan -no-color > plan.txt
    gh pr create --title "feat: add egress rule" --body-file plan.txt
    ```

    Read the plan before posting it: Terraform redacts only values marked `sensitive`, so a plan can contain passwords, keys or internal addresses, and anyone who can read the PR can read them. Many teams have CI post the plan instead, with output masking configured. [GitHub CLI (gh)](github_cli.md) covers `gh pr create` in more depth.

-   :material-tag-check: **Protected Branches**

    ---

    **Why it matters:** The workflow only holds if `main` can't be changed outside it. Branch protection is a repository setting, off by default, that blocks direct pushes and requires approvals and passing CI before a merge; it can also require **signed commits**, so every change on `main` is cryptographically tied to its author (`git config commit.gpgsign true`, with a GPG or SSH signing key).

    ```bash title="Check Whether main Is Actually Protected" linenums="1"
    gh api repos/{owner}/{repo}/branches/main/protection   # (1)!
    gh api repos/{owner}/{repo}/rules/branches/main        # (2)!
    ```

    1. Classic branch protection. A `404` ("Branch not protected") means none is configured; reading it needs admin access to the repository.
    2. Repository [rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets), the newer mechanism. An empty list `[]` means no ruleset applies; `main` is protected if either command shows rules.

-   :material-undo: **Revert Strategy**

    ---

    **Why it matters:** If an infrastructure change causes an incident, the fastest way back is often `git revert`, not a hand-rolled fix. Practice it before it's needed under pressure.

    ```bash title="Revert a Bad Commit Without Rewriting History" linenums="1"
    git switch -c revert/egress-rule origin/main
    git revert a1b2c3d
    git push -u origin revert/egress-rule
    gh pr create --fill
    ```

    The revert goes through a pull request like any other change; branch protection usually allows a fast-tracked review, and the CI checks still run.

    ![Running git revert on a bad commit, showing the new commit it creates that undoes the change](../images/terminal/git_revert.gif)

    `revert` creates a new commit that undoes the change; the bad commit stays in history, which is what an incident review needs.

</div>

## Practice Problems

??? question "Practice Problem 1: Rebase vs Merge"

    You are on a feature branch and `main` has moved forward. You want to incorporate those changes while keeping your own commits at the top of the history. Which command do you use?

    ??? tip "Solution"

        ```bash title="Rebase Your Branch onto Updated main" linenums="1"
        git fetch origin
        git rebase origin/main
        ```

        `rebase` reapplies your commits on top of the new base, resulting in a cleaner, linear history.

??? question "Practice Problem 2: Validating After Conflict"

    You just resolved a conflict in a Kubernetes `Deployment.yaml`. What is the most important thing to do before committing the resolution?

    ??? tip "Solution"

        Validate it. `git diff --check` finds leftover conflict markers, `yq` or `yamllint` confirms the YAML parses, and a schema validator such as `kubeconform` confirms it's still a valid `Deployment`. `kubectl diff -f Deployment.yaml` goes further and shows what would change in the cluster, but it needs access to a live cluster, which a CI job or laptop may rightly not have. An indentation error from a manual resolution can stop the deployment pipeline, or worse, deploy a valid but different manifest.

## Key Takeaways

| Action | Command / Strategy |
|:-------|:-------------------|
| **Syncing main** | `git switch main && git pull --ff-only` |
| **Branching**| `git switch -c <type>/<description>` |
| **Updating a branch** | `git fetch origin && git rebase origin/main` |
| **Cleaning** | `git commit --amend` (for fixups, before pushing) |
| **Validating**| `git diff --check`, `yq '.' <file>`, `kubeconform` |
| **Protecting main** | Branch protection or rulesets: reviews, CI, signed commits |
| **Undoing** | `git revert`, through a pull request |

## What's Next

- **[GitHub CLI (gh): Workflow Automation](github_cli.md)** — opening and reviewing the pull requests this workflow builds toward, without leaving the terminal.

## Further Reading

### Official Documentation

- [Git Branching - Workflows](https://git-scm.com/book/en/v2/Git-Branching-Branching-Workflows) - From the Pro Git book.
- [GitHub Flow](https://docs.github.com/en/get-started/using-github/github-flow) - A simple, branch-based workflow.
- [About commit signature verification](https://docs.github.com/en/authentication/managing-commit-signature-verification/about-commit-signature-verification) - Signing commits with GPG or SSH keys.

### Related Tools & Alternatives

- [Trunk Based Development](https://trunkbaseddevelopment.com/) - An alternative to long-lived feature branches.
- [GitLab: Branching strategies](https://docs.gitlab.com/user/project/repository/branches/strategies/) - Workflows including environment branches (staging, production).

### Deep Dives

- [How Parsers Work](https://cs.bradpenney.io/efficiency/how_parsers_work/) - Why a YAML file either parses or it doesn't, and why validating after a manual conflict resolution isn't optional.
