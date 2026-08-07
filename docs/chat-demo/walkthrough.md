# Aurora Synthetic Scenario Demo Walkthrough

This walkthrough uses the governed CLI directly. A future chat layer should map
natural-language questions to these stable operations.

```bash
mvp01 scenario list
mvp01 scenario show synthetic-s1
mvp01 scenario explain synthetic-s1
mvp01 scenario compare synthetic-r1 synthetic-s1
mvp01 scenario generate synthetic-s1
mvp01 artifact list
mvp01 provenance verify
mvp01 aurora run --request docs/chat-demo/requests/list_scenarios.json
mvp01 aurora run --request docs/chat-demo/requests/explain_s1.json
mvp01 aurora run --request docs/chat-demo/requests/generate_s1.json
mvp01 aurora run --request docs/chat-demo/requests/create_gap_s1.json
mvp01 aurora run --request docs/chat-demo/requests/refuse_f3.json
```

The expected response is not "this is a real AOI." The expected response is:

```text
This is a deterministic synthetic-only analogue with registered provenance and
known synthetic truth masks. It is suitable for workflow and benchmark
mechanics testing, not field-seismic validation.
```
