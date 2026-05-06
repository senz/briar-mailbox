# AGENTS.md (docs/runbooks/)

This directory contains **runbooks**: operational procedures intended to be executed by humans (or agents) in a predictable way.

Runbooks are not design docs. They should be step-by-step, include prerequisites, and be copy/paste friendly.

## Project context

- Project: **Briar Mailbox**
- Hardened container definition: [hardened container file](../../Containerfile.hardened)

## Conventions

- **One topic per file**, named `kebab-case` with the md extension.
- Prefer **commands + expected result** over narrative.
- Include rollback notes when steps are destructive.
- Use relative links to repo files (example: [hardened container file](../../Containerfile.hardened)).

## Suggested frontmatter (optional but recommended)

```yaml
---
title: Build and run hardened container
created: 2026-05-06
updated: 2026-05-06
module: containers
tags: [container, hardened, distroless]
---
```

## Runbooks

- [Build hardened container](build-hardened-container.md): build and run the hardened container safely.
