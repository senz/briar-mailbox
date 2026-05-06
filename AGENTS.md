# AGENTS.md (root)

This file is guidance for contributors and agentic tooling working in this repository.

## Upstream + fork context

- **Upstream**: `https://code.briarproject.org/briar/briar-mailbox` (this repo is a fork).
- **Remote**: upstream is configured as `origin`.
- **Fork divergences**: tracked under `docs/differences/` (see `docs/differences/README.md`).

To inspect the current delta:

```bash
git fetch origin
git log --oneline origin/main..HEAD
```

## Repository layout

- **`mailbox-android/`**: Android app (Hilt, Navigation Safe Args).
- **`mailbox-core/`**: Ktor HTTP server (Netty), auth, setup flow, file routing, H2 persistence.
- **`mailbox-lib/`**: production wiring + Tor Linux natives/bundling.
- **`mailbox-cli/`**: server CLI entrypoint; builds fat JARs for Linux targets.
- **`tools/`**:
  - `tools/security-audit/`: optional scanners runner script.
  - `tools/mailbox-link-qr/`: Python `uv` tool to render a PNG QR from a `briar-mailbox://…` link.
- **Docs**: `docs/` (see `docs/AGENTS.md`).

## Architecture (high level)

Mailbox is a buffer for Briar message delivery: contacts upload/download messages via a mailbox that is more consistently online than phones. Connections happen over Tor.

- **Server**: Ktor routes in `mailbox-core` handle `/setup`, contacts, folders, and file upload/download.
- **Auth model**: bearer tokens per owner/contact; setup token for initial pairing (see `docs/security-audit/REPORT.md` for notes).
- **Storage**: data lives under \(XDG\) data home; on hardened container defaults to `/data`.

## Build, test, lint

This is a multi-module Gradle project (`settings.gradle` includes `mailbox-core`, `mailbox-android`, `mailbox-cli`, `mailbox-lib`).

### Pre-commit (recommended)

This repo uses `pre-commit` with a small “gentlemen’s set” (whitespace/EOF/LF, secret scanning, Markdown lint, agnix validation).

Install:

```bash
pre-commit install
```

Run on the whole repo:

```bash
pre-commit run -a
```

`agnix` is used in strict mode to validate `AGENTS.md` files and related agent configuration. See `.pre-commit-config.yaml`.

### Common developer commands

```bash
./gradlew --no-daemon check lint
./gradlew --no-daemon :mailbox-core:test
```

### Build Linux CLI fat JAR

```bash
./gradlew --no-daemon x86LinuxJar
./gradlew --no-daemon aarch64LinuxJar
```

### Code style

- **Kotlin**: ktlint via Gradle plugin (see `gradle/ktlint.gradle`).
- **Java**: Checkstyle config at `config/checkstyle/checkstyle.xml` (see `gradle/checkstyle.gradle`).

## Containers

Two build paths exist:

- **`Dockerfile`**: standard Temurin 11 runtime.
- **`Containerfile.hardened`**: hardened image:
  - runtime **Distroless** (`cc-debian12:nonroot`) pinned by digest
  - runs as **UID/GID 65532**
  - **read-only root filesystem friendly**
  - no shell in runtime image

See the runbook at `docs/runbooks/build-hardened-container.md`.

## CI

- GitLab CI config: `.gitlab-ci.yml` runs `./gradlew --no-daemon check lint` and triggers a reproducibility pipeline on tags.

## Documentation conventions

- Prefer **relative links** between docs inside the repo.
- Keep operational procedures in `docs/runbooks/` (step-by-step, copy/paste friendly).
- Track fork changes under `docs/differences/` so rebases are predictable.

## Related agent docs

- `docs/AGENTS.md`
- `docs/runbooks/AGENTS.md`
- `docs/differences/AGENTS.md`
