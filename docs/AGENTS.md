# AGENTS.md (docs/)

This file describes how documentation in this repository is organized and maintained.

## Structure

- **`docs/security-audit/`**: project-local security audit notes and supply-chain guidance.
  - [Security audit report](security-audit/REPORT.md): audit narrative, findings, container notes.
  - [Supply-chain notes](security-audit/SUPPLY_CHAIN.md): Gradle dependency verification PGP rollout plan.
- **`docs/runbooks/`**: operational runbooks (procedures; copy/paste friendly).
- **`docs/differences/`**: catalog of fork deltas vs upstream (`origin`).

Root-level docs of interest:

- [Repository README](../README.md): high-level overview, deployment notes, hardened container intro.
- [HTTP API documentation](../API.md): API documentation.

## Conventions

- **Relative links**: prefer relative links within the repo (work in GitLab/GitHub mirrors).
- **Runbooks vs design docs**:
  - `docs/runbooks/`: *how to do X* (steps, commands, expected outputs, rollback).
  - elsewhere: rationale/architecture/threat analysis.
- **Keep fork accounting explicit**: any divergence from upstream should be recorded under `docs/differences/`.
- **Markdown linting**: `pre-commit` runs `markdownlint` with a repository config ([`../.markdownlint.json`](../.markdownlint.json)) tuned to this project’s existing style.

## Entry points

- Runbooks index and rules: [runbooks instructions](runbooks/AGENTS.md)
- Fork-differences policy: [differences instructions](differences/AGENTS.md)
