---
title: Deploy Briar Mailbox as a Portainer stack
created: 2026-05-06
updated: 2026-05-06
module: containers
tags: [container, portainer, compose, hardened]
---

## Scope

Deploy the same Compose definition as in [`examples/docker-compose.yml`](../../examples/docker-compose.yml) using **Portainer** (Docker Standalone or Swarm, depending on your Portainer setup). Menu labels differ slightly between Portainer versions; adapt names like **Stacks** → **Add stack** as needed.

## Prerequisites

- Portainer managing the target Docker host.
- Image available on that host: either **pull** `briar/mailbox:hardened` from your registry, or **build** on the host / in CI and push, then pull (see [Build hardened container](build-hardened-container.md)).

## Create the stack

1. Open Portainer → **Stacks** (or **Stacks / Compose**) → **Add stack**.
2. Name the stack (for example `briar-mailbox`).
3. Set **Build method** to **Web editor** (or **Repository** if you point at this Git repo and path `examples/docker-compose.yml`).
4. Paste the contents of [`examples/docker-compose.yml`](../../examples/docker-compose.yml).
5. Deploy the stack.

Expected: stack shows **Running**; the mailbox container starts without crash loops.

## First-start permissions

If the container exits with permission errors writing under `/data`, the Docker volume may still be root-owned. On the Docker host, fix the named volume used by the stack (volume name **briar-mailbox-compose-data**):

```bash
docker run --rm -v briar-mailbox-compose-data:/data alpine:3.21 \
  sh -c 'mkdir -p /data/tmp && chown -R 65532:65532 /data'
```

Then **Restart** the stack or container in Portainer.

## Updates

When a new image tag is published:

1. Pull or rebuild on the host if needed.
2. In Portainer, **Recreate** the container or **Update** the stack so it uses the new image (depending on your workflow).

## Rollback

- To remove the application but keep the volume: remove the stack in Portainer **without** deleting the volume (check Portainer options).
- To wipe data: remove the stack and delete Docker volume `briar-mailbox-compose-data` on the host (`docker volume rm briar-mailbox-compose-data`).

## Related

- [Run Docker Compose locally](run-docker-compose.md)
- [Deploy TrueNAS Custom App](deploy-truenas-custom-app.md)
