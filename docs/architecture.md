# Architecture

The package is organized around governance, registry, provenance, data,
baselines and metrics modules. CLI commands call the same typed application
functions used by tests.

Assumptions recorded for Phase 0:

- Synthetic artifacts are stored under local `data/` roots.
- Runtime code must not make outbound network requests.
- Artifact identifiers are the only supported inputs after registration.
- Approval files are external governance records and are never created or edited
  by the application.
- Deferred scientific methods raise explicit `NotImplementedError`.
