# Second Life ♻️

**Snap the thing you're about to throw away. Second Life tells you the best way to keep it out of the landfill, and shows you the impact.**

Built for Arbiter Hacks V1 — *Rethinking Waste* track.

## The problem
The US sends about 146 million tons of municipal waste to landfill every year, half of everything it throws out (US EPA, 2018 data). A lot of it is broken-but-fixable stuff: headphones with a cracked hinge, jeans with one tear, a lamp with a loose socket. People toss these things because the decision is hard in the moment. They don't know whether it can be fixed, how to fix it, which bin it goes in, or whether recycling it actually helps.

## What it does
1. **Photo in.** Take a picture of the item and add a note if you like ("left ear stopped working").
2. **Diagnosis.** A vision model identifies the item, guesses its weight and what it's made of, spots the likely fault, and flags hazards such as lithium batteries or mains power.
3. **Ranked routes.** You get 3–5 realistic options ordered by the waste hierarchy (**repair → reuse/resell/donate → repurpose → recycle → landfill**), each with step-by-step instructions, cost, time, where to take it, and safety notes.
4. **Impact.** Each option shows how many kg it keeps out of landfill, the CO₂e it avoids, and the money it saves compared with buying new.
5. **Your ledger.** Tap "I'll do this" to log the decision. The dashboard adds up the kg diverted, CO₂e avoided and dollars saved, in plain-language equivalents.

## How it works
```
photo ──► vision model ──► Diagnosis (item, weight, materials, fault, routes)   [structured JSON, schema-validated]
                               │
                               ▼
                     impact.py (deterministic)  ──►  kg diverted, CO₂e avoided, $ saved
                               │
                               ▼
                       FastAPI ──► web UI ──► SQLite impact ledger
```
- **The model never invents the carbon numbers.** It estimates only what the item is and what it's made of. All impact math is done in `app/impact.py` from fixed material factors (rounded from US EPA WARM and product life-cycle studies), so results are consistent and checkable.
- **Structured output.** The model must return JSON matching a Pydantic schema (`app/schema.py`), so the UI never has to parse free text.
- **Three providers, auto-selected:**
  - **Claude** (`claude-opus-5-5`) when Anthropic credentials are present.
  - **Local Ollama vision model** (default `qwen2.5vl:7b`). It's free and private, and the photo never leaves your computer.
  - **Demo mode** with recorded sample answers, so the app always runs (for example, for judges without a key).
- **Safety built in.** Hazard detection, and the model is told never to suggest opening sealed batteries.

## Run it
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# pick ONE model option (or none for demo mode):
ollama pull qwen2.5vl:7b                 # local & free
# or: ant auth login  (or export ANTHROPIC_API_KEY=...)

uvicorn app.main:app --reload
# open http://localhost:8000
```
Force a provider with `SECOND_LIFE_PROVIDER=claude|ollama|demo`. Change the local model with `OLLAMA_MODEL=...`.

Tests: `pytest -q`

## Measuring success
See [docs/impact.md](docs/impact.md).

## Built with
Python, FastAPI, Pydantic, SQLite, vanilla JS/CSS, Anthropic Claude API, Ollama.
AI tools used in development: Claude (Anthropic) helped write the code and docs; the team reviewed, tested and can explain every part.

## License
MIT
