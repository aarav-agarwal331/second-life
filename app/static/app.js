const $ = (id) => document.getElementById(id);
let file = null;

fetch("/api/health").then(r => r.json()).then(h => {
  $("provider").textContent = h.provider === "demo" ? "demo mode (sample answers)" : `model: ${h.provider}`;
});

$("photo").addEventListener("change", (e) => {
  file = e.target.files[0];
  if (!file) return;
  $("preview").src = URL.createObjectURL(file);
  $("preview").hidden = false; $("dropText").hidden = true; $("go").disabled = false;
});

$("go").addEventListener("click", async () => {
  $("go").disabled = true; $("status").textContent = "Looking closely…";
  const fd = new FormData();
  fd.append("photo", file); fd.append("note", $("note").value);
  fd.append("replacement_cost", $("cost").value || 0);
  try {
    const r = await fetch("/api/analyze", { method: "POST", body: fd });
    const body = await r.json();
    if (!r.ok) throw new Error(body.detail || r.statusText);
    render(body); $("status").textContent = "";
  } catch (err) {
    $("status").textContent = err.message;
  } finally { $("go").disabled = false; }
});

function render({ diagnosis: d, impacts }) {
  $("result").hidden = false;
  $("item").textContent = d.item + (d.confidence < 0.6 ? " (best guess)" : "");
  $("condition").textContent = `${d.condition} Likely issue: ${d.likely_fault}. About ${d.est_weight_kg} kg.`;
  $("hazards").hidden = !d.hazards.length;
  $("hazards").textContent = d.hazards.length ? "⚠️ Careful: " + d.hazards.join(", ") : "";
  const box = $("routes"); box.innerHTML = "";
  d.routes.forEach((r, i) => {
    const imp = impacts[i];
    const el = document.createElement("div");
    el.className = `card route ${r.kind}`;
    el.innerHTML = `
      <div class="kind">${i === 0 ? "Best option · " : ""}${r.kind}</div>
      <h3></h3>
      <div class="meta"><span>${r.feasibility}</span><span>~${r.time_minutes} min</span>
        <span>${r.est_cost_usd ? "$" + r.est_cost_usd : "free"}</span><span class="where"></span></div>
      <ol></ol><p class="warn safety"></p>
      <p class="impact">Keeps ${imp.kg_diverted} kg out of landfill · avoids ~${imp.kg_co2e_avoided} kg CO₂e${imp.money_saved_usd ? " · saves $" + imp.money_saved_usd : ""}</p>
      <button class="secondary">I'll do this</button>`;
    el.querySelector("h3").textContent = r.title;
    el.querySelector(".where").textContent = "📍 " + r.where;
    r.steps.forEach(s => { const li = document.createElement("li"); li.textContent = s; el.querySelector("ol").appendChild(li); });
    el.querySelector(".safety").textContent = r.safety_note;
    el.querySelector("button").onclick = async (ev) => {
      ev.target.disabled = true; ev.target.textContent = "Logged ✓";
      const s = await fetch("/api/commit", { method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ item: d.item, route: r.kind, ...imp }) }).then(r => r.json());
      showLedger(s);
    };
    box.appendChild(el);
  });
  box.scrollIntoView({ behavior: "smooth" });
}

function showLedger(s) {
  $("sItems").textContent = s.items; $("sKg").textContent = s.kg_diverted;
  $("sCo2").textContent = s.kg_co2e; $("sUsd").textContent = "$" + s.usd_saved;
  $("equiv").textContent = s.kg_co2e ? `That's like not driving ${s.equivalents.miles_not_driven} miles, or ${s.equivalents.phone_charges.toLocaleString()} phone charges.` : "";
  $("recent").innerHTML = "";
  s.recent.forEach(x => { const li = document.createElement("li"); li.textContent = `${x.item} → ${x.route} (${x.co2} kg CO₂e)`; $("recent").appendChild(li); });
}
fetch("/api/ledger").then(r => r.json()).then(showLedger);
