const messages = document.querySelector("#messages");
const form = document.querySelector("#chat-form");
const input = document.querySelector("#message");
const chips = document.querySelector("#chips");
const context = document.querySelector("#context");
const trust = document.querySelector("#trust");
const visual = document.querySelector("#visual");
const visualEmpty = document.querySelector("#visual-empty");
const reset = document.querySelector("#reset");

const examples = [
  "What synthetic geological environments do we have?",
  "Generate a difficult salt-influenced basin.",
  "Explain the geology in plain English.",
  "Show me the fault truth overlay.",
  "Remove eight contiguous crosslines.",
  "Reconstruct it using linear interpolation.",
  "Now try nearest neighbour.",
  "Which method performed better?",
  "Verify the provenance.",
  "Use F3 instead.",
];

function addMessage(role, text) {
  const div = document.createElement("div");
  div.className = `message ${role}`;
  const meta = document.createElement("span");
  meta.className = "meta";
  meta.textContent = role === "user" ? "You" : "Aurora";
  div.append(meta, document.createTextNode(text));
  messages.append(div);
  messages.scrollTop = messages.scrollHeight;
}

function setChips(items) {
  chips.replaceChildren();
  for (const item of items.length ? items : examples.slice(0, 4)) {
    const chip = document.createElement("button");
    chip.type = "button";
    chip.className = "chip";
    chip.textContent = item;
    chip.addEventListener("click", () => send(item));
    chips.append(chip);
  }
}

function updateContext(session) {
  context.replaceChildren();
  const rows = [
    ["Scenario", session.current_scenario || "-"],
    ["Reference", session.current_reference || "-"],
    ["Gap", session.current_gap_mask || "-"],
    ["Observed", session.current_observed_volume || "-"],
    ["Prediction", session.current_prediction || "-"],
    ["Last render", session.last_render || "-"],
    ["Gate A", "FALSE"],
    ["Gate B", "FALSE"],
  ];
  for (const [key, value] of rows) {
    const dt = document.createElement("dt");
    const dd = document.createElement("dd");
    dt.textContent = key;
    dd.textContent = value;
    context.append(dt, dd);
  }
}

function updateTrust(payload) {
  trust.textContent = JSON.stringify(payload.claim_context, null, 2);
}

function updateVisual(artifactId) {
  if (!artifactId) return;
  visual.src = `/artifact/${encodeURIComponent(artifactId)}?t=${Date.now()}`;
  visual.hidden = false;
  visualEmpty.hidden = true;
}

async function send(text) {
  addMessage("user", text);
  input.value = "";
  const response = await fetch("/api/chat", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ message: text }),
  });
  const payload = await response.json();
  if (!response.ok) {
    addMessage("aurora", payload.error || "The request failed.");
    return;
  }
  addMessage("aurora", payload.message);
  updateContext(payload.session);
  updateTrust(payload);
  updateVisual(payload.visual_artifact_id);
  setChips(payload.suggested_actions || []);
}

async function refreshContext() {
  const response = await fetch("/api/context");
  const payload = await response.json();
  updateContext(payload.session);
  updateTrust(payload);
}

form.addEventListener("submit", (event) => {
  event.preventDefault();
  const text = input.value.trim();
  if (text) send(text);
});

reset.addEventListener("click", refreshContext);

addMessage(
  "aurora",
  "Ask me about synthetic scenarios, truth overlays, reconstruction tests, provenance, or F3 gate refusals."
);
setChips(examples);
refreshContext();
