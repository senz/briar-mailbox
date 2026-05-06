---
title: Run Briar Mailbox with Docker Compose
created: 2026-05-06
updated: 2026-05-06
module: containers
tags: [container, compose, hardened]
---

## Scope

Run the hardened mailbox image using [`examples/docker-compose.yml`](../../examples/docker-compose.yml) from a clone of this repository (or a copy of that file).

## Prerequisites

- Docker with Compose v2 (`docker compose version`).
- For a local image: completed build per [Build hardened container](build-hardened-container.md), or another registry providing `briar/mailbox:hardened`.

## Build the image (optional)

If you do not pull a prebuilt image, build from the repo root:

```bash
docker build -f Containerfile.hardened -t briar/mailbox:hardened .
```

Alternatively, uncomment the `build:` block in [`examples/docker-compose.yml`](../../examples/docker-compose.yml) and run `docker compose -f examples/docker-compose.yml build`.

## Prepare the data volume

The process runs as **UID/GID 65532**. A new named Docker volume is usually owned by `root`, so the mailbox cannot write under `/data` until permissions are fixed.

Create the named volume used by the compose file (or rely on Compose to create `briar-mailbox-compose-data` on first start), then run a one-off fix:

```bash
docker volume create briar-mailbox-compose-data 2>/dev/null || true
docker run --rm -v briar-mailbox-compose-data:/data alpine:3.21 \
  sh -c 'mkdir -p /data/tmp && chown -R 65532:65532 /data'
```

For a **bind mount** instead of the named volume, create a directory and `chown` it to `65532:65532`, then change the compose file to use that path (not covered in the stock example).

## Start and stop

From the **repository root**:

```bash
docker compose -f examples/docker-compose.yml up -d
```

Expected: containers start without error; `docker compose -f examples/docker-compose.yml ps` shows the mailbox service running.

Logs:

```bash
docker compose -f examples/docker-compose.yml logs -f
```

Stop without removing volumes:

```bash
docker compose -f examples/docker-compose.yml down
```

## Data location

- Named volume name: **briar-mailbox-compose-data** (see [`examples/docker-compose.yml`](../../examples/docker-compose.yml)).
- Inspect on the host: `docker volume inspect briar-mailbox-compose-data`.

## Rollback / destructive steps

- Removing the volume **deletes mailbox data**. Only run when you intend to wipe the mailbox:

  ```bash
  docker compose -f examples/docker-compose.yml down -v
  ```

## Related

- [Build hardened container](build-hardened-container.md)
- [Deploy Portainer stack](deploy-portainer-stack.md)
- [Deploy TrueNAS Custom App](deploy-truenas-custom-app.md)
