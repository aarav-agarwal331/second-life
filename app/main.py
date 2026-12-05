from pathlib import Path
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from . import impact, ledger
from .providers import pick_provider
from .schema import Analysis

app = FastAPI(title="Second Life")
provider = pick_provider()
MAX_BYTES = 5 * 1024 * 1024
TYPES = {"image/jpeg", "image/png", "image/webp", "image/gif"}


@app.get("/api/health")
def health():
    return {"provider": provider.name}


@app.get("/api/example", response_model=Analysis)
def example():
    """A recorded analysis shown on first load, so the page opens in a working state."""
    from .providers import DemoProvider
    d = DemoProvider().diagnose(b"", "image/png", "headphones")
    return Analysis(diagnosis=d, impacts=impact.impacts(d, 79), provider="example")


@app.post("/api/analyze", response_model=Analysis)
async def analyze(photo: UploadFile = File(...), note: str = Form(""), replacement_cost: float = Form(0)):
    if photo.content_type not in TYPES:
        raise HTTPException(415, "Upload a JPEG, PNG, WebP or GIF photo.")
    data = await photo.read()
    if len(data) > MAX_BYTES:
        raise HTTPException(413, "Photo is over 5 MB. Try a smaller one.")
    try:
        d = provider.diagnose(data, photo.content_type, note[:300])
    except Exception as e:  # surface a readable message to the UI
        raise HTTPException(502, f"Analysis failed: {e}")
    return Analysis(diagnosis=d, impacts=impact.impacts(d, replacement_cost), provider=provider.name)


class Commit(BaseModel):
    item: str
    route: str
    kg_diverted: float
    kg_co2e_avoided: float
    money_saved_usd: float


@app.post("/api/commit")
def commit(c: Commit):
    ledger.record(c.item, c.route, c.kg_diverted, c.kg_co2e_avoided, c.money_saved_usd)
    return ledger_summary()


@app.get("/api/ledger")
def ledger_summary():
    s = ledger.summary()
    s["equivalents"] = impact.equivalents(s["kg_co2e"])
    return s


app.mount("/", StaticFiles(directory=Path(__file__).parent / "static", html=True), name="static")
