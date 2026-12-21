{
const $ = (id) => document.getElementById(id);
const LABEL = { repair: "Repair", reuse: "Reuse", resell: "Resell", donate: "Donate", repurpose: "Repurpose", recycle: "Recycle", compost: "Compost", landfill: "Landfill" };
let file = null;

let isDemo = false;
fetch("/api/health").then(r => r.json()).then(h => {
  isDemo = h.provider === "demo";
  $("provider").textContent = h.provider === "demo" ? "Running in demo mode: answers are recorded samples." : `Analysis by ${h.provider}`;
});

$("photo").addEventListener("change", (e) => {
  file = e.target.files[0];
  if (!file) return;
  $("preview").src = URL.createObjectURL(file);
  $("photo").parentElement.classList.add("has");
  $("go").disabled = false;
});

$("go").addEventListener("click", async () => {
  $("go").disabled = true; $("status").textContent = "Looking closely at your photo…";
  const fd = new FormData();
  fd.append("photo", file); fd.append("note", $("note").value);
  fd.append("replacement_cost", $("cost").value || 0);
  try {
    const r = await fetch("/api/analyze", { method: "POST", body: fd });
    const body = await r.json();
    if (!r.ok) throw new Error(body.detail || "Something went wrong. Try again.");
    render(body, false); $("status").textContent = "";
  } catch (err) { $("status").textContent = err.message; }
  finally { $("go").disabled = false; }
});

function el(tag, cls, text) { const n = document.createElement(tag); if (cls) n.className = cls; if (text != null) n.textContent = text; return n; }

function render({ diagnosis: d, impacts }, isExample) {
  $("exampleNote").hidden = !(isExample || isDemo);
  $("exampleNote").textContent = isExample ? "Example: what you'd see for a pair of cracked headphones." : "Demo mode: this is a recorded sample answer, not an analysis of your photo. Add a model (see README) for real results.";
  $("exampleNote").classList.toggle("demo", !isExample && isDemo);
  $("item").textContent = d.item + (d.confidence < 0.6 ? " (best guess)" : "");
  $("condition").textContent = `${d.condition} Likely issue: ${d.likely_fault.toLowerCase()}. About ${d.est_weight_kg} kg.`;
  $("hazards").hidden = !d.hazards.length;
  $("hazards").textContent = d.hazards.length ? "Careful: contains " + d.hazards.join(", ") + "." : "";

  // chart: every route plus landfill as the zero baseline
  const rows = d.routes.map((r, i) => ({ k: LABEL[r.kind], v: impacts[i].kg_co2e_avoided }));
  if (!d.routes.some(r => r.kind === "landfill")) rows.push({ k: "Landfill", v: 0 });
  const max = Math.max(...rows.map(r => r.v), 0.1);
  const best = Math.max(...rows.map(r => r.v));
  const c = $("chart"); c.replaceChildren();
  rows.forEach(r => {
    const track = el("div", "track"); const bar = el("div", "bar" + (r.v === best && r.v > 0 ? " best" : ""));
    bar.style.width = (100 * r.v / max).toFixed(1) + "%"; track.append(bar);
    c.append(el("span", "k", r.k), track, el("span", "v", `${r.v} kg`));
  });

  const box = $("routes"); box.replaceChildren();
  d.routes.forEach((r, i) => {
    const imp = impacts[i];
    const det = el("details", "route" + (i === 0 ? " best" : "")); det.open = i === 0;
    const sum = el("summary");
    const head = el("div"); head.append(el("div", "kind", i === 0 ? `${r.kind} · best option` : r.kind), el("h4", null, r.title));
    sum.append(head, el("span", "open", "Show steps"));
    const meta = el("p", "meta");
    [["Effort", r.feasibility], ["Time", `~${r.time_minutes} min`], ["Cost", r.est_cost_usd ? "$" + r.est_cost_usd : "free"], ["Where", r.where]]
      .forEach(([a, b]) => { const s = el("span"); s.append(a + " ", el("b", null, b)); meta.append(s); });
    const ol = el("ol"); r.steps.forEach(s => ol.append(el("li", null, s)));
    const saves = el("p", "meta"); saves.append(el("b", null, `Saves ${imp.kg_co2e_avoided} kg CO₂e, keeps ${imp.kg_diverted} kg out of landfill${imp.money_saved_usd ? `, $${imp.money_saved_usd} back in your pocket` : ""}.`));
    const btn = el("button", null, isExample ? "Try it with your own photo" : "I'll do this");
    btn.disabled = isExample;
    btn.onclick = async () => {
      btn.disabled = true; btn.textContent = "Logged";
      const s = await fetch("/api/commit", { method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ item: d.item, route: r.kind, ...imp }) }).then(x => x.json());
      showLedger(s);
    };
    det.append(sum, meta, ol);
    if (r.safety_note) det.append(el("p", "safety", r.safety_note));
    det.append(saves, btn);
    box.append(det);
  });
}

function showLedger(s) {
  $("sItems").textContent = s.items; $("sKg").textContent = s.kg_diverted;
  $("sCo2").textContent = s.kg_co2e; $("sUsd").textContent = "$" + s.usd_saved;
  if (s.items) $("equiv").textContent = `${s.kg_co2e} kg CO₂e is about ${s.equivalents.miles_not_driven} miles not driven in an average car, or ${s.equivalents.phone_charges.toLocaleString()} phone charges.`;
  $("recent").replaceChildren(...s.recent.map(x => { const li = el("li"); li.append(el("b", null, x.item), `${LABEL[x.route] || x.route} · ${x.co2} kg CO₂e`); return li; }));
}

fetch("/api/example").then(r => r.json()).then(a => render(a, true));
fetch("/api/ledger").then(r => r.json()).then(showLedger);
}
