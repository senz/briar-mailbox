# AGENTS.md (docs/differences/)

This directory tracks **all divergences** of this fork from upstream (`origin` at `https://code.briarproject.org/briar/briar-mailbox`).

## Project context

- Project: **Briar Mailbox**
- Fork delta index: [differences index](README.md)

Goals:

- Make rebases predictable.
- Keep fork-only features explicit.
- Provide a paper trail for security/ops-sensitive changes (e.g. containers, auth, filesystem).

## What belongs here

Add/update an entry when:

- A commit is **not** a clean cherry-pick from upstream.
- You introduce an **orthogonal** change (new tooling, new container variant, new docs policy).
- You harden security/ops behavior (setup/auth changes, filesystem permissions, token handling).

## Minimal requirement

Maintain [the differences index](README.md) as a catalog of current divergences.

Optionally add **one file per divergence** when it warrants more detail than the index.

## Naming

For individual divergence writeups, use:

- `NNNN-short-slug` with the md extension (example: 0001-atomic-setup)

Keep the slug stable so links don’t churn across rebases.

## How to compute the delta

```bash
git fetch origin
git log --oneline origin/main..HEAD
git diff --stat origin/main..HEAD
```

## Suggested per-entry structure

- **What changed**
- **Why**
- **Upstream status**: upstreamed / MR open / not planned / fork-only
- **Operational impact**: build, runtime, deployment, security
- **Files/modules touched**
