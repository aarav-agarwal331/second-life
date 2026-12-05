import json, os
from pathlib import Path
os.environ["SECOND_LIFE_PROVIDER"] = "demo"
from fastapi.testclient import TestClient
from app import impact, ledger
from app.main import app
from app.schema import Diagnosis

SAMPLES = Path(__file__).resolve().parent.parent / "samples"
PNG = bytes.fromhex("89504e470d0a1a0a0000000d4948445200000001000000010806000000"
                    "1f15c4890000000d49444154789c6300010000000500010d0a2db40000000049454e44ae426082")


def load(name):
    return Diagnosis.model_validate_json((SAMPLES / f"{name}.json").read_text())


def test_samples_validate():
    for n in ("headphones", "jeans", "lamp"):
        assert load(n).routes


def test_repair_beats_recycle_and_landfill_is_zero():
    d = load("headphones")
    repair = impact.route_impact(d, "repair", 80, 14)
    recycle = impact.route_impact(d, "recycle", 80, 0)
    landfill = impact.route_impact(d, "landfill", 80, 0)
    assert repair.kg_co2e_avoided > recycle.kg_co2e_avoided > landfill.kg_co2e_avoided == 0
    assert repair.money_saved_usd == 66 and landfill.kg_diverted == 0


def test_fractions_are_normalised():
    d = load("jeans")
    doubled = d.model_copy(update={"materials": [m.model_copy(update={"fraction": m.fraction * 2}) for m in d.materials]})
    assert impact.route_impact(d, "reuse", 0, 0) == impact.route_impact(doubled, "reuse", 0, 0)


def test_analyze_and_ledger(tmp_path, monkeypatch):
    monkeypatch.setattr(ledger, "DB", tmp_path / "l.db")
    monkeypatch.setattr(ledger.summary, "__defaults__", (tmp_path / "l.db",))
    monkeypatch.setattr(ledger.record, "__defaults__", (tmp_path / "l.db",))
    c = TestClient(app)
    r = c.post("/api/analyze", files={"photo": ("x.png", PNG, "image/png")}, data={"note": "my jeans", "replacement_cost": "50"})
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["diagnosis"]["item"].startswith("Denim") and len(body["impacts"]) == 3
    first = body["impacts"][0]
    s = c.post("/api/commit", json={"item": "jeans", "route": first["kind"], **{k: first[k] for k in ("kg_diverted", "kg_co2e_avoided", "money_saved_usd")}}).json()
    assert s["items"] == 1 and s["kg_co2e"] == first["kg_co2e_avoided"]


def test_rejects_non_images():
    r = TestClient(app).post("/api/analyze", files={"photo": ("x.txt", b"hi", "text/plain")})
    assert r.status_code == 415
