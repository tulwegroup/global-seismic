# Aurora Conversational Command Layer v0.1

Status: deterministic command layer

## Purpose

Aurora v0.1 accepts structured `QueryRequest` JSON and routes it through the
governed MVP-01 engine. It is not an LLM chatbot. A future language model may
interpret user intent, but this layer validates parameters, checks permissions
and executes only supported operations.

## Command

```bash
mvp01 aurora run --request docs/chat-demo/requests/list_scenarios.json
```

Every response contains:

- `machine_result`
- `human_explanation`
- `suggested_actions`

## Supported Intents

- `project_status`
- `list_scenarios`
- `show_scenario`
- `explain_scenario`
- `generate_scenario`
- `validate_scenario`
- `compare_scenarios`
- `create_gap`
- `run_baseline`
- `compare_reconstructions`
- `render_artifact`
- `show_provenance`
- `verify_provenance`
- `check_permission`
- `explain_refusal`

## Safety Boundary

The command layer does not grant data access. F3 and controlled-data operations
remain governed by Gate A and Gate B. Refused operations return structured
refusal results and plain-language explanations.

## Visual Rendering

Diagnostic rendering is available through:

```bash
mvp01 scenario render synthetic-aoi-reference-v1 \
  --overlay-artifact synthetic-aoi-reference-v1-fault-truth-v1
```

Rendered PNGs are registered as synthetic `rendered_image` artifacts with
provenance.

