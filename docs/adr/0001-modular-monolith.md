# ADR 0001 — Use a modular Django monolith

Accepted on December 23, 2026.

## Context

LabWatch serves dashboards and scans public sites. A slow external site should never delay a dashboard request. One developer maintains both workloads, which share opportunities and subscriptions.

## Decision

Keep accounts, catalogue and discovery in separate Django modules sharing PostgreSQL. Build one application image. Run the web server and a one-off scan command in separate containers through Docker Compose on one Azure VM. A systemd timer starts scheduled scans. Caddy handles HTTPS.

Dashboard requests read stored results. Manual refresh requests queue work for the worker. The worker performs network calls outside database transactions.

## Consequences

The web process and worker share migrations and business rules. They can run separately but share a release and compete for VM resources. A VM outage affects both.

An independent scanner service would require a network contract and separate deployment. Revisit it if scanning needs independent releases or stronger isolation.

## Verification

Simulate a slow source during a scan. Confirm that the dashboard still returns the last successful results before the scan finishes.
