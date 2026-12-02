"""SQLite catalogue built reproducibly from the supplied motorcycle table."""
import hashlib
import json
from pathlib import Path
import re
import sqlite3

ROOT = Path(__file__).parent
SOURCE = ROOT / "data" / "bike_details.txt"
DATABASE = ROOT / "data" / "catalogue.sqlite3"
OVERRIDES = ROOT / "data" / "catalogue_sources.json"


def table_rows():
    overrides = json.loads(OVERRIDES.read_text(encoding="utf-8"))
    for line in SOURCE.read_text(encoding="utf-8-sig").splitlines():
        columns = line.split("\t")
        if len(columns) != 3 or not re.match(r"^(Honda|Yamaha|Bajaj|TVS|Suzuki|Hero) ", columns[0]):
            continue
        label, period, fuel_text = columns
        years = re.findall(r"\d{4}", period)
        if not years:
            continue
        brand = "Hero Honda" if label.startswith("Hero Honda ") else label.split()[0]
        fuels = [fuel for token, fuel in [("carburetor", "carb"), ("efi", "efi"), ("electric", "electric")]
                 if token in fuel_text.lower() and (token != "electric" or fuel_text == "Electric")]
        row = dict(id=re.sub(r"[^a-z0-9]+", "-", label.lower()).strip("-"),
                   brand=brand, label=label, period=period,
                   year_from=int(years[0]), year_to=int(years[1]) if len(years) > 1 else None,
                   fuels=fuels, fuel=fuels[0] if len(fuels) == 1 else None,
                   starting=None, verification="Supplied table · not independently verified",
                   reference=["Supplied bike table (approximate periods)", "/catalogue-source.txt"],
                   source_note="Production periods are approximate, not registration years. Export specifications may differ.")
        if label in overrides:
            row.update(overrides[label])
        yield row


def initialize():
    fingerprint = hashlib.sha256(SOURCE.read_bytes() + OVERRIDES.read_bytes() + b"schema-1").hexdigest()
    with sqlite3.connect(DATABASE) as db:
        db.execute("CREATE TABLE IF NOT EXISTS metadata (key TEXT PRIMARY KEY, value TEXT)")
        previous = db.execute("SELECT value FROM metadata WHERE key='fingerprint'").fetchone()
        if previous and previous[0] == fingerprint:
            return
        db.execute("CREATE TABLE IF NOT EXISTS variants (id TEXT PRIMARY KEY, brand TEXT, label TEXT, record TEXT)")
        db.execute("DELETE FROM variants")
        db.executemany("INSERT INTO variants VALUES (?, ?, ?, ?)",
                       [(r["id"], r["brand"], r["label"], json.dumps(r)) for r in table_rows()])
        db.execute("CREATE INDEX IF NOT EXISTS variants_brand ON variants(brand)")
        db.execute("INSERT OR REPLACE INTO metadata VALUES ('fingerprint', ?)", (fingerprint,))


def catalogue(brand):
    with sqlite3.connect(DATABASE) as db:
        return {row[0]: json.loads(row[1]) for row in db.execute(
            "SELECT id, record FROM variants WHERE brand = ? ORDER BY label", (brand,))}


initialize()
