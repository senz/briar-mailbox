---
title: Deploy Briar Mailbox on TrueNAS SCALE (Custom App)
created: 2026-05-06
updated: 2026-05-06
module: containers
tags: [container, truenas, hardened]
---

## Scope

Install **Briar Mailbox** on **TrueNAS SCALE** using a **container image** (Custom App / install from image). This avoids submitting a Helm chart to the TrueNAS catalog. UI wording varies by SCALE version; look for **Apps**, then **Discover Apps** → **Custom App**, or **Launch Docker Image**, depending on release.

## Prerequisites

- An **applications pool** selected in TrueNAS (Apps settings).
- Optional but recommended: datasets for persistent data with preset **Apps** (see TrueNAS docs for dataset layout; do not place long-lived data only under `ix-apps` if you need straightforward recovery).
- A published OCI image (for example `briar/mailbox:hardened` from your registry).

## Image and user

- **Image**: the hardened mailbox image (same as [`Containerfile.hardened`](../../Containerfile.hardened)), e.g. `briar/mailbox:hardened`.
- **User / Group**: **65532** / **65532** (Distroless `nonroot` in that image).

## Storage

Mount storage at **`/data`** inside the container:

- **Recommended:** **Host Path** to a dataset you created for mailbox data (for example `.../briar-mailbox/data`).
- **Test:** **ixVolume** is possible; data lifecycle differs from host paths (see TrueNAS documentation).

Ensure the mount is writable by UID **65532**. If the UI offers **ACL** for host paths, align permissions with the run-as user (full control for 65532 is typical for app data).

## Security / read-only root

The Compose example uses `read_only: true` and dropped capabilities. TrueNAS may expose only a subset of these in the wizard. Prioritize **writable `/data`** and **run as 65532**; enable read-only root or capability dropping only if the UI supports it without breaking startup.

## Networking / ports

Do **not** publish HTTP ports for normal operation: the Briar mailbox is reached via **Tor** (onion service), not by exposing the embedded HTTP server on the LAN. Skip host port mapping unless you have a dedicated debugging need.

## After install

Use application **Logs** in TrueNAS to confirm startup. The runtime image has **no shell**; debugging is log-based (same as [Build hardened container](build-hardened-container.md)).

## Not the same as catalog documentation

- **[Community App Tutorial Template](https://apps.truenas.com/getting-started/contributing-to-apps/template/)** on the TrueNAS Apps Market site is for **writing a documentation article**, not for packaging this app as a chart.
- Listing the app in the **official/community catalog** requires contributing to the TrueNAS charts workflow (separate process). Custom App does not require that.

## Related

- [Run Docker Compose locally](run-docker-compose.md)
- [Deploy Portainer stack](deploy-portainer-stack.md)
