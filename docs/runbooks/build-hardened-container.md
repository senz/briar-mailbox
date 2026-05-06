---
title: Build and run hardened container
created: 2026-05-06
updated: 2026-05-06
module: containers
tags: [container, hardened, distroless]
---

## Build and run `Containerfile.hardened`

This runbook builds and runs the hardened OCI image defined in `Containerfile.hardened`.

## Scope

- Build the image locally (Podman or Docker).
- Run it with a reduced attack surface: read-only root filesystem, no new privileges, no Linux capabilities, non-root user.

## Prerequisites

- Podman or Docker installed.
- Sufficient disk space for multi-stage build.
- Network access to pull base images referenced by digest.

## Build

Podman:

```bash
podman build -f Containerfile.hardened -t briar/mailbox:hardened .
```

Docker:

```bash
docker build -f Containerfile.hardened -t briar/mailbox:hardened .
```

## Prepare a writable data volume (`/data`)

The hardened image runs as **UID/GID 65532**. Fresh *named volumes* are typically owned by `root`, so the process cannot write until permissions are fixed.

### Option A (named volume + one-shot chown)

```bash
docker volume create briar-mailbox-data
docker run --rm -v briar-mailbox-data:/data alpine:3.21 \
  sh -c 'mkdir -p /data/tmp && chown -R 65532:65532 /data'
```

### Option B (bind mount a directory owned by 65532)

```bash
mkdir -p ./mailbox-data/tmp
sudo chown -R 65532:65532 ./mailbox-data
```

## Run (hardened flags)

Named volume:

```bash
docker run --name briar-mailbox-hardened \
  --read-only \
  --security-opt=no-new-privileges:true \
  --cap-drop=ALL \
  --user 65532:65532 \
  --volume briar-mailbox-data:/data \
  briar/mailbox:hardened
```

Bind mount:

```bash
docker run --name briar-mailbox-hardened \
  --read-only \
  --security-opt=no-new-privileges:true \
  --cap-drop=ALL \
  --user 65532:65532 \
  --volume "$PWD/mailbox-data:/data" \
  briar/mailbox:hardened
```

## Notes / troubleshooting

- The runtime image is **Distroless**: there is **no shell** inside the container.
  - Use `docker logs briar-mailbox-hardened` for debugging.
- `TMPDIR` is set to `/data/tmp` in `Containerfile.hardened`; make sure it exists and is writable.

## Digest refresh procedure

`Containerfile.hardened` pins three base images by digest. When refreshing, update the `FROM …@sha256:…` lines.

Example (Docker):

```bash
docker pull eclipse-temurin:11-jdk-jammy
docker pull eclipse-temurin:21-jre-noble
docker pull gcr.io/distroless/cc-debian12:nonroot

docker image inspect eclipse-temurin:11-jdk-jammy --format '{{index .RepoDigests 0}}'
docker image inspect eclipse-temurin:21-jre-noble --format '{{index .RepoDigests 0}}'
docker image inspect gcr.io/distroless/cc-debian12:nonroot --format '{{index .RepoDigests 0}}'
```

## Kubernetes (security context sketch)

Use a `securityContext` consistent with UID 65532 and a writable volume mounted at `/data`:

```yaml
spec:
  securityContext:
    runAsNonRoot: true
    runAsUser: 65532
    runAsGroup: 65532
    fsGroup: 65532
    seccompProfile:
      type: RuntimeDefault
  containers:
    - name: briar-mailbox
      image: briar/mailbox:hardened
      securityContext:
        allowPrivilegeEscalation: false
        readOnlyRootFilesystem: true
        capabilities:
          drop: ["ALL"]
      volumeMounts:
        - name: mailbox-data
          mountPath: /data
  volumes:
    - name: mailbox-data
      persistentVolumeClaim:
        claimName: briar-mailbox-pvc
```
