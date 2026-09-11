# ADR-002 — Docker-ephemeral sandbox model

Status: accepted. Date: 2026-09-11.

Context: agent-generated code must be executed without endangering the host.

Decision: one ephemeral container per execution, spawned by the worker via the
sandbox manager, destroyed afterwards. Default `SAFE_EXECUTION` +
`NETWORK_DISABLED` with timeout/CPU/mem/process caps and secret filtering.

Consequences: strong isolation at the cost of per-run container startup
(~seconds). Never execute generated commands on the host (Rule 5).
