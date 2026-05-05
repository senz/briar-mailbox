#!/usr/bin/env bash
# Optional security scanners for briar-mailbox (run from repo root or any cwd).
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$ROOT"

echo "== briar-mailbox security scanners ($ROOT) =="
echo ""

if command -v trivy >/dev/null 2>&1; then
  echo "--- trivy fs (HIGH,CRITICAL) ---"
  trivy fs --severity HIGH,CRITICAL --quiet "$ROOT" || true
else
  echo "trivy: not installed (https://aquasecurity.github.io/trivy)"
fi

if command -v grype >/dev/null 2>&1; then
  echo "--- grype dir ---"
  grype dir:"$ROOT" || true
else
  echo "grype: not installed (https://github.com/anchore/grype)"
fi

if command -v osv-scanner >/dev/null 2>&1; then
  echo "--- osv-scanner ---"
  osv-scanner -r "$ROOT" || true
else
  echo "osv-scanner: not installed (https://google.github.io/osv-scanner)"
fi

echo ""
echo "--- Gradle: H2 artifact ---"
if [[ -x ./gradlew ]]; then
  ./gradlew :mailbox-core:dependencyInsight --dependency h2database --configuration runtimeClasspath 2>/dev/null | tail -n 40 || true
else
  echo "gradlew not found or not executable"
fi

MP="$ROOT/tools/mailbox-link-qr"
if [[ -f "$MP/pyproject.toml" ]]; then
  echo ""
  echo "--- mailbox-link-qr: pip-audit ---"
  if command -v pip-audit >/dev/null 2>&1; then
    (cd "$MP" && pip-audit) || true
  elif command -v uv >/dev/null 2>&1; then
    (cd "$MP" && uv tool run pip-audit) || (cd "$MP" && uv run --with pip-audit pip-audit) || true
  elif command -v python3 >/dev/null 2>&1; then
    (cd "$MP" && python3 -m pip_audit) 2>/dev/null || echo "pip-audit: pip install pip-audit"
  else
    echo "pip-audit missing; install with: pip install pip-audit"
  fi
fi

echo ""
echo "Done."
