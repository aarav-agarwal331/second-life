"""Household impact ledger (SQLite): every decision the user commits to is logged so
the dashboard can show kg kept out of landfill and CO2e avoided over time."""
import sqlite3, time
from pathlib import Path

DB = Path(__file__).resolve().parent.parent / "data" / "ledger.db"


def _conn(path: Path = DB):
    path.parent.mkdir(exist_ok=True)
    c = sqlite3.connect(path)
    c.execute("""CREATE TABLE IF NOT EXISTS decisions(
        id INTEGER PRIMARY KEY, ts REAL, item TEXT, route TEXT,
        kg_diverted REAL, kg_co2e REAL, usd_saved REAL)""")
    return c


def record(item, route, kg, co2, usd, path: Path = DB):
    with _conn(path) as c:
        c.execute("INSERT INTO decisions(ts,item,route,kg_diverted,kg_co2e,usd_saved) VALUES(?,?,?,?,?,?)",
                  (time.time(), item, route, kg, co2, usd))


def summary(path: Path = DB) -> dict:
    with _conn(path) as c:
        n, kg, co2, usd = c.execute("SELECT COUNT(*), COALESCE(SUM(kg_diverted),0), COALESCE(SUM(kg_co2e),0), "
                                    "COALESCE(SUM(usd_saved),0) FROM decisions").fetchone()
        by_route = dict(c.execute("SELECT route, COUNT(*) FROM decisions GROUP BY route").fetchall())
        recent = [dict(zip(("item", "route", "kg", "co2"), r)) for r in
                  c.execute("SELECT item, route, kg_diverted, kg_co2e FROM decisions ORDER BY ts DESC LIMIT 8")]
    return {"items": n, "kg_diverted": round(kg, 2), "kg_co2e": round(co2, 1), "usd_saved": round(usd),
            "by_route": by_route, "recent": recent}
