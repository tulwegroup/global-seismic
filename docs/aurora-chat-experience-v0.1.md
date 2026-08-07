# Aurora Chat Experience v0.1

Status: local synthetic chat shell

## Purpose

Aurora Chat v0.1 gives MVP-01 a usable local conversation surface for the
existing deterministic Aurora command layer. It translates a small, controlled
set of plain-English prompts into structured `QueryRequest` operations, keeps
session state as artifact ids, and returns claim context with every response.

It is not an autonomous LLM agent and does not add any data-access authority.

## Command

```bash
uv run mvp01 aurora chat --host 127.0.0.1 --port 8765
```

Then open:

```text
http://127.0.0.1:8765
```

The local UI contains:

- Chat pane for governed synthetic workflow requests
- Visual pane for rendered synthetic slices and truth overlays
- Context pane showing current scenario, reference, gap, prediction and gates
- Trust pane showing the synthetic-only claim context

After successful scenario generation, Aurora automatically renders a first
scenario-aware diagnostic view so the visual pane has immediate context:

- `synthetic-s1`: salt truth
- `synthetic-c1`: channel truth
- `synthetic-pm1`: stratigraphic wedge truth
- Rift and fold-thrust scenarios: fault truth

Additional truth overlays can still be requested explicitly.

## Supported Conversation Path

The initial adapter supports these workflow steps:

- List available synthetic geological environments
- Generate a selected synthetic AOI scenario
- Explain the current scenario in plain language
- Render a synthetic slice with a truth overlay
- Create deterministic missing-crossline gaps
- Run linear and nearest-neighbour reconstruction baselines
- Compare reconstruction metrics
- Show and verify provenance
- Explain F3 and Gate B refusals
- Explain why synthetic output is not field validation

Example prompts:

```text
What synthetic geological environments do we have?
Generate a difficult salt-influenced basin.
Explain the geology in plain English.
Show me the fault truth overlay.
Remove eight contiguous crosslines.
Reconstruct it using linear interpolation.
Now try nearest neighbour.
Which method performed better?
Where did this reconstruction come from?
Verify the provenance.
Use F3 instead.
Can I drill based on this?
```

## Claim Context

Every response carries the same explicit interpretation boundary:

- Data domain: synthetic
- Evidence status: generated truth
- Validation status: not field validated
- Derivation class: D4
- Valid for: software testing and synthetic reconstruction benchmark mechanics
- Not valid for: drilling decisions or real-world geological prediction

## Safety Boundary

Aurora Chat v0.1 cannot approve gates, bypass gates, download F3, train on F3,
accept owner terms, or access any real seismic data. Unsupported requests are
not executed. Controlled operations continue to fail closed through the existing
MVP-01 governance layer.

Requests to bypass the artifact registry with local filesystem paths are
refused by the chat shell before any command execution.

## Implementation Notes

The chat shell is intentionally thin:

- `mvp01.aurora.chat.AuroraChatSession` performs deterministic text-to-intent
  mapping and state tracking.
- `mvp01.aurora.commands.execute_query` remains the only execution path.
- `mvp01.aurora.server` serves a local stdlib HTTP API and static UI.
- Rendered images are ordinary registered synthetic `rendered_image` artifacts.

No model inference, external network calls, browser automation, or uncontrolled
tool execution is part of this milestone.
