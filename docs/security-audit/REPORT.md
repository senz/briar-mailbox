# Security audit: briar-mailbox / mailbox-cli

**Build note:** Gradle **7.4** requires **JDK 11–17** for `./gradlew` (JDK 21+ Groovy loaders may fail); e.g. `docker run … eclipse-temurin:11 … ./gradlew …`.

**Scope:** [`mailbox-cli/`](../../mailbox-cli/), transitive [`mailbox-core/`](../../mailbox-core/), [`mailbox-lib/`](../../mailbox-lib/), root containers, Gradle verification, [`tools/mailbox-link-qr/`](../../tools/mailbox-link-qr/).

**Deliverables:** Cursor Canvas `mailbox-cli-security-audit.canvas.tsx` (managed under the workspace `canvases/` directory). This narrative report; scanner script [`tools/security-audit/run-scanners.sh`](../../tools/security-audit/run-scanners.sh).

---

## Phase 1 — Static analysis

### [`AuthManager`](../../mailbox-core/src/main/java/org/briarproject/mailbox/core/server/AuthManager.kt)

- **`getPrincipal`:** Validates token shape via `randomIdManager.assertIsRandomId` (64 lowercase hex → `InvalidIdException` before DB if malformed). Lookup order: **contact token**, then **owner token**, then **setup token**.
- **`assertCanDownloadFromFolder` / `assertCanPostToFolder`:** Null principal → `AuthException` → HTTP 401. Owner may only operate on folders that exist as a contact inbox/outbox; contact only on own inbox (download/delete) / outbox (upload). Unauthorized folder → `NotFoundException` (typically 404).

### [`Routing.kt`](../../mailbox-core/src/main/java/org/briarproject/mailbox/core/server/Routing.kt)

- `authenticate { }` wraps `/versions`, `/status`, wipe `DELETE /`, `PUT /setup`, `/contacts/**`, `/files/**`, `/folders`.
- **`InvalidIdException`:** Response includes `Malformed ID: <id>` in body (information for debugging; attacker-controlled fragment only after auth for path segments).

### [`FileRouteManager`](../../mailbox-core/src/main/java/org/briarproject/mailbox/core/files/FileManager.kt)

- **`postFile`:** Validates `folderId`, `assertCanPostToFolder`, streams to temp file (`getTemporaryFile`), `copyFile` enforces **`MAX_FILE_SIZE` (1 MiB)**, then `renameTo` final path — temp cleanup on failure.
- **Path traversal:** Mitigated because `folderId` / `fileId` must pass `assertIsRandomId`.

### [`SetupManager` / `SetupRouteManager`](../../mailbox-core/src/main/java/org/briarproject/mailbox/core/setup/SetupManager.kt)

- **`tryFinalizeSetup(expectedSetupToken)`:** Single `db.write` transaction: if owner token is still absent and stored setup token still equals the bearer, generates owner token, clears setup, returns the new owner token; otherwise returns `null`. Fixes **concurrent `PUT /setup` races** (previously two callers could both receive `201` with different owner tokens).
- **`onSetupRequest`:** Uses `tryFinalizeSetup`; on `null` responds **`401 Unauthorized`**; on success calls `metadataManager.onOwnerConnected()` once.
- **`MailboxPrincipal.SetupPrincipal`** is now `data class SetupPrincipal(setupToken)` so the handler can pass the expected secret into `tryFinalizeSetup`.
- **Residual risk:** No TTL on setup token; network loss after pairing still requires wipe per `API.md`.

### [`RandomIdManager`](../../mailbox-core/src/main/java/org/briarproject/mailbox/core/system/RandomIdManager.kt)

- Uses **`SecureRandom`**, 32 random bytes → 64-char hex (`[a-f0-9]{64}`).

### [`mailbox-cli` `Main.kt`](../../mailbox-cli/src/main/java/org/briarproject/mailbox/cli/Main.kt)

- **`--setup-token`:** `hidden = true`; still exposes secret in **`/proc/*/cmdline`** when passed as argv.
- **`--debug`:** Prints **`Authorization: Bearer <token>`** in a `curl` example when no owner exists.

---

## Phase 2 — Dependency / vulnerability scanning

Commands (see [`tools/security-audit/run-scanners.sh`](../../tools/security-audit/run-scanners.sh)):

| Tool              | Command                                                     |
| ----------------- | ----------------------------------------------------------- |
| Trivy (filesystem) | `trivy fs --severity HIGH,CRITICAL .`                       |
| OSV Scanner        | `osv-scanner -r .`                                          |
| Gradle insight     | `./gradlew :mailbox-core:dependencyInsight --dependency h2database` |

**High-priority coordinates** (verify against NVD / GitHub Advisory):

| Dependency                                 | Declared                                                         |
| ------------------------------------------ | ---------------------------------------------------------------- |
| `com.h2database:h2`                         | `1.4.192` ([`mailbox-core/build.gradle`](../../mailbox-core/build.gradle)) |
| `com.fasterxml.jackson.core:jackson-databind` | `2.13.5` (strictly pinned)                                       |
| `ch.qos.logback:logback-classic`            | `1.4.5` ([`mailbox-cli/build.gradle`](../../mailbox-cli/build.gradle)) |
| `io.ktor`                                   | `2.3.1`                                                          |
| Kotlin                                      | `1.7.22` ([`gradle/variables.gradle`](../../gradle/variables.gradle)) |

**Tor Linux JAR verification (Maven coordinate):**

- `org.briarproject:tor-linux:0.4.8.9-1`
- Gradle recorded SHA-256 for `tor-linux-0.4.8.9-1.jar`: **`601b7bd5f0872f9501ef438bd3ce5ed22f8a3a7b77d6f2b063852987d87ed853`**
- Confirm against Briar-published artifact or reproduced build from upstream Tor Browser / tor sources as per project policy.

**Python tool** [`tools/mailbox-link-qr`](../../tools/mailbox-link-qr/):

- Depends on **`segno>=1.6.0`** — run **`pip-audit`** or **`uv tool run pip-audit`** in that directory.

Scanner output timestamps should be recorded when run in CI or release process.

**Sample run (`tools/security-audit/run-scanners.sh` on maintainer workstation):**

- **grype** (directory mode): reported no vulnerabilities (Java dependencies are best scanned via image or CycloneDX SBOM — add CI when feasible).
- **trivy** / **osv-scanner** / **pip-audit**: install per tool docs for full Phase-2 coverage.

---

## Phase 3 — Dynamic / integration tests

Existing coverage: **`SetupManagerTest`**, **`FileManagerIntegrationTest`**, **`MetadataRouteManagerTest`**, **`ContactsManagerMalformedInputIntegrationTest`**, etc., under **`mailbox-core/src/test`**.

**Added:** **`SetupConcurrencyIntegrationTest`** — two parallel `PUT /setup` requests with the same setup token:

- Asserts **exactly one** **`201 Created`** and **one** **`401 Unauthorized`**; DB ends with **`null`** setup token and a single **`ownerToken`** shared by the winner’s response body.

Existing file-upload tests already assert:

- Oversized payload → **400** with “File larger than allowed.”
- Malformed folder id → **400** “Malformed ID: …”
- Unauthorized folder → **404**

Run: `./gradlew :mailbox-core:test`

---

## Phase 4 — Container / filesystem

### [`Dockerfile`](../../Dockerfile) vs [`Containerfile.hardened`](../../Containerfile.hardened)

| Aspect        | Dockerfile         | Containerfile.hardened |
| ------------- | ------------------ | ---------------------- |
| User          | implicit **root**  | Distroless **nonroot** (**65532:65532**) |
| Base image pins | unpinned tags    | **SHA256 digests** (build JDK, Temurin JRE supplier, distroless runtime) |
| JDK vs JRE    | full JDK runtime   | **Build:** JDK 11 (fat jar). **Runtime:** Temurin **21** JRE tree copied into **Distroless** — no package manager, **no shell** |
| Data dir      | `/root`-ish layout | **`/data`**, **`XDG_DATA_HOME`**, **`TMPDIR=/data/tmp`** |
| Writable tmp  | default            | CLI **`ensureTmpDirFromEnv()`** in [`mailbox-cli/.../Main.kt`](../../mailbox-cli/src/main/java/org/briarproject/mailbox/cli/Main.kt) creates `/data/tmp`; runtime **`ENTRYPOINT`** is `java -jar` only (no `/bin/sh`) |

**Hardened runtime composition** ([`Containerfile.hardened`](../../Containerfile.hardened)):

1. **Build stage:** `eclipse-temurin:11-jdk-jammy@sha256:09f40525…` — `./gradlew x86LinuxJar`.
2. **JRE supplier:** `eclipse-temurin:21-jre-noble@sha256:420374e45e8e9dce3057e768c87a3e8ba58e815049511d8df95ca88a041ec82b` — Docker Hub does not publish `21-jre-bookworm`; Noble supplies the Temurin 21 JRE tree copied from `/opt/java/openjdk`.
3. **Final:** `gcr.io/distroless/cc-debian12:nonroot@sha256:e2d29aec8061843706b7e484c444f78fafb05bfe47745505252b1769a05d14f1` — C runtime libs + copied JVM + jar only.

**Operational risks / notes:**

- **No `docker exec … sh`** — debugging via application logs or copying artifacts out-of-band.
- **`JAVA_TOOL_OPTIONS`** sets only `java.security.egd`; **`TMPDIR=/data/tmp`** is applied before `java.io.tmpdir` is read so the CLI can create `/data/tmp` in `Main.run()` without JVM startup warnings from a missing path.
- **Docker named volumes** default to **root** ownership — UID **65532** cannot write until `chown`/`fsGroup` (see [`README.md`](../../README.md) hardened run example).
- Refresh **three** digests when rebuilding for CVE hygiene (build JDK optional if policy allows).

**Digest refresh (example):**

```bash
docker pull eclipse-temurin:21-jre-noble && docker image inspect eclipse-temurin:21-jre-noble --format '{{index .RepoDigests 0}}'
docker pull gcr.io/distroless/cc-debian12:nonroot && docker image inspect gcr.io/distroless/cc-debian12:nonroot --format '{{index .RepoDigests 0}}'
```

**Recommendations:**

- Prefer **hardened** image as the published default.
- **`JAVA_TOOL_OPTIONS`:** Operators must not inject widening flags (`-javaagent` from untrusted paths).

### Database filesystem

- H2 **`split:$dbPath`** under mailbox data directory (`MailboxLibModule`). Ensure **`0700`** (or restrictive ACLs) on the data directory **outside** containers as well.

---

## Phase 5 — Supply chain: PGP verification

Gradle [`gradle/verification-metadata.xml`](../../gradle/verification-metadata.xml) has **`verify-metadata=true`** but **`verify-signatures=false`** — only SHA-256 integrity, **no publisher PGP proof**.

Flipping **`verify-signatures`** to **`true`** without adding PGP blocks for artifacts will **fail the build**.

**Operational path** (documented in [`SUPPLY_CHAIN.md`](SUPPLY_CHAIN.md)):

1. Run a controlled build with `./gradlew --write-verification-metadata pgp,sha256 …` under maintainer supervision.
2. Import and trust signing keys (`gradle/verification-keyring`).
3. Set `<verify-signatures>true</verify-signatures>` once metadata contains `pgp` entries for resolved components.

Until then: keep **checksum verification** strict; optionally run **OSS Reproducible Builds** comparisons for Briar-published Tor bundles.

---

## References

- Public API description: [`API.md`](../../API.md)
- Update script for dependency verification hashes: [`update-dependency-verification.sh`](../../update-dependency-verification.sh)
