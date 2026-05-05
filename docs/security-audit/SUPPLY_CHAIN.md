# Gradle dependency verification: enabling PGP

Current [`gradle/verification-metadata.xml`](../../gradle/verification-metadata.xml) enforces **`sha256`** checksums with **`verify-signatures`** set to **`false`**.

## Why not flip the flag in one edit?

Gradle requires **either**:

- **`pgp` entries** alongside (or instead of pure sha256-only) artifact metadata when `verify-signatures` is **`true`**, or
- **explicit `trusted-key` / `ignored-key` configuration** aligned with verified keys,

for each resolved artifact group. Turning **`verify-signatures`** on immediately typically fails with unresolved PGP signatures for hundreds of Maven coordinates (Android toolchain, Kotlin compiler, Briar forks, Tor JARs, etc.).

## Recommended rollout

1. **Use a disposable clone or branch.**

2. **Generate enriched metadata** (maintainer workstation with network):

   ```bash
   ./gradlew --write-verification-metadata pgp,sha256 \
       :mailbox-cli:x86LinuxJar \
       :mailbox-android:assembleDebug \
       --no-configuration-cache
   ```

   Narrower tasks can be used if full Android assemble is undesirable; coverage must match whatever CI validates.

3. **Review diff** — new `<artifact>` nodes gain `<pgp value="…"/>` or related trust metadata.

4. **Configure key ring** ([official Gradle docs — dependency verification](https://docs.gradle.org/current/userguide/dependency_verification.html)):

   - Export trusted public keys used by Gradle, Sonyatype, Maven Central, Briar-published artifacts (`org.briarproject`).
   - Store under `gradle/` e.g. `verification-keyring.gpg` referenced from `gradle.properties` if required by your Gradle version.

5. **Set** `<verify-signatures>true</verify-signatures>` in `verification-metadata.xml` **only after** Gradle reports **verification succeeded**.

6. **CI:** Run `./gradlew build` (or trimmed task matching production) so verification runs on every PR.

## Tor-specific note

Artifacts such as **`org.briarproject:tor-linux`** are binaries inside JAR wrappers. SHA-256 in metadata proves **immutable bytes for that Maven revision**; **PGP proves** Maven Central / Briar signer identity once keys are wired. Operational teams should additionally compare published hashes with reproducible upstream Tor releases per project release notes.
