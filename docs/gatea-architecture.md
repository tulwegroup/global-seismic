# Gate-A Architecture

Gate A extends the Phase-0 fail-closed foundation with custodian-only intake
tooling. The software has two modes: tooling mode with synthetic fixtures and
controlled execution mode when an external Gate-A approval validates.

Controlled data must live outside the repository under `GATEA_ROOT`. The root
contains approval, immutable source archives, terms evidence, quarantine, clean
candidate, SEG-Y audit, Zarr candidate, evidence, logs and reports directories.

Only `mvp01.gatea.download` may import `httpx`; all other runtime modules remain
network-free. Clean and Zarr candidates are prepared as Gate-B-controlled
artifacts and are not released to developers.
