# Fork differences vs upstream

Upstream repository: `https://code.briarproject.org/briar/briar-mailbox` (configured as `origin`).

This directory tracks the deltas of this fork to keep rebases and audits predictable.

To list the current divergence:

```bash
git fetch origin
git log --oneline origin/main..HEAD
```

## Current divergences (7 commits)

> Ordering here is oldest-to-newest by local history for easier rebasing.

### `b7aa96d` — fix(core): finalize setup atomically

- **What changed**: setup finalization moved into a single DB write transaction so parallel `PUT /setup` calls cannot both succeed.
- **Why**: prevent race condition where two concurrent setup requests could both return `201` with different owner tokens.
- **Upstream status**: not tracked here yet (fork-local); consider upstreaming as a security hardening.
- **Touched**: `mailbox-core` (setup manager / routing).

### `495a0df` — fix(lib): tolerate chmod failures on data dir

- **What changed**: do not abort startup when `chmod(0700)` on the data directory fails.
- **Why**: more robust behavior on filesystems/containers where chmod is ineffective or constrained.
- **Upstream status**: fork-local.
- **Touched**: `mailbox-lib` (data dir initialization / permissions).

### `827509f` — fix(cli): create TMPDIR and sync java.io.tmpdir

- **What changed**: ensure `TMPDIR` exists (used for JVM temp files), and align `java.io.tmpdir` early in CLI lifecycle.
- **Why**: required for hardened deployments with read-only root filesystem and `/data/tmp` semantics.
- **Upstream status**: fork-local.
- **Touched**: `mailbox-cli`.

### `9110b17` — feat: hardened container + QR PNG helper

- **What changed**:
  - added `Containerfile.hardened` hardened OCI build
  - added `tools/mailbox-link-qr/` helper to render a PNG QR from `briar-mailbox://…` setup links
- **Why**:
  - reduce runtime attack surface (Distroless, nonroot, digest pinning)
  - improve UX when terminal ASCII QR is unreadable
- **Upstream status**: fork-local (container hardening may be upstreamable; helper tool may be optional upstream).
- **Touched**: `Containerfile.hardened`, `tools/mailbox-link-qr/`.

### `c18a833` — build(container): distroless runtime with Temurin 21 JRE

- **What changed**: hardened image runtime uses Distroless plus Temurin 21 JRE copied from an official Temurin image; bases are pinned by digest.
- **Why**: smaller and more locked-down runtime; no shell/package manager in final layer.
- **Upstream status**: fork-local.
- **Touched**: `Containerfile.hardened`.

### `15c9e22` — docs: security audit notes and hardened container operations

- **What changed**: introduced local security audit documentation and operational guidance, including scanner runner script references.
- **Why**: maintain a transparent, project-local record of security findings and supply-chain posture.
- **Upstream status**: fork-local (some content may be upstreamable depending on upstream policy).
- **Touched**: `docs/security-audit/`, `tools/security-audit/`.

### `2170e1c` — ci: GitHub Actions push hardened image to GHCR

- **What changed**: added `.github/workflows/hardened-container.yml` to build `Containerfile.hardened` on pushes to `hardening`, publish to `ghcr.io`, attach BuildKit SBOM/provenance, Syft SPDX SBOM, and GitHub attestations (including registry push).
- **Why**: automate publishing of the hardened image on GitHub with SBOM and provenance aligned with supply-chain best practices.
- **Upstream status**: fork-local (GitHub-specific; upstream uses GitLab CI).
- **Touched**: `.github/workflows/hardened-container.yml`.
