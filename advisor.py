"""Catalogue lookup and guided consultation."""
import json
from pathlib import Path
import sqlite3
from engine import infer

DATA = json.loads(Path(__file__).with_name("knowledge.json").read_text(encoding="utf-8"))
UNKNOWN = ("unknown", "other", None)


def catalogue(brand):
    # Small deterministic catalogue, recreated per request for isolation.
    with sqlite3.connect(":memory:") as db:
        db.row_factory = sqlite3.Row
        db.execute("""CREATE TABLE variant (
          id TEXT PRIMARY KEY, brand TEXT, label TEXT, kind TEXT,
          fuel TEXT, starting TEXT, source TEXT)""")
        db.executemany("INSERT INTO variant VALUES (?, ?, ?, ?, ?, ?, ?)", DATA["variants"])
        return {row["id"]: dict(row) for row in db.execute(
            "SELECT * FROM variant WHERE brand = ? ORDER BY label", (brand,))}


def consult(answers):
    if not isinstance(answers, dict) or any(not isinstance(v, str) for v in answers.values()):
        raise ValueError("Submit an object containing selected answer values.")
    previous, facts = [], {}
    variant = None

    def ask(key, prompt=None, reason=None, options=None):
        if prompt is None:
            prompt, reason, options = DATA["questions"][key]
        choices = dict(options)
        selected = answers.get(key)
        if selected is None:
            return {"status": "question", "question": {
                "id": key, "prompt": prompt, "reason": reason, "options": options},
                "history": previous, "variant": variant}
        if selected not in choices:
            raise ValueError(f"Invalid selection for {key}.")
        facts[key] = selected
        previous.append({"id": key, "prompt": prompt, "label": choices[selected]})
        return None

    def special(message):
        return {"status": "result", "history": previous, "message": message,
                "variant": variant, "facts": facts, "results": [], "trace": []}

    if response := ask("brand"):
        return response
    models = catalogue(facts["brand"])
    if models:
        options = [(key, row["label"]) for key, row in models.items()]
        options += [("other", "My model is not listed"), ("unknown", "I don’t know")]
        if response := ask("model", "Which version do you have?",
                           "The catalogue uses Sri Lankan variants and their documented equipment.", options):
            return response
        row = models.get(facts["model"])
        if row:
            variant = {**row, "reference": DATA["sources"][row["source"]]}
            if response := ask("match"):
                return response
            if facts["match"] != "yes":
                variant = None

    catalogued_fuel = variant and variant["fuel"]
    if catalogued_fuel:
        facts["fuel_system"] = catalogued_fuel
    else:
        if response := ask("fuel_system"):
            return response
        if facts["fuel_system"] == "electric":
            return special("This consultation covers petrol motorcycles and scooters. Use the electric bike’s manual or contact its service centre.")
        if facts["fuel_system"] == "unknown":
            if response := ask("fuel_mark"):
                return response

    if response := ask("hazard"):
        return response
    if facts["hazard"] == "yes":
        return special("Stop starting attempts and seek professional assistance. Mention the leak, smoke, smell, or heat you observed.")
    starter_prompt, starter_reason, starter_options = DATA["questions"]["starter"]
    if variant and variant["starting"] == "electric":
        # Let a rider's direct observation override an incorrect variant match.
        starter_reason += " The matched reference lists an electric starter."
    if response := ask("starter", starter_prompt, starter_reason, starter_options):
        return response
    if facts["starter"] == "unknown":
        facts["documented_starter"] = (
            "electric" if variant and variant["starting"] == "electric" else "unknown"
        )
    if response := ask("symptom"):
        return response

    derived, _, _ = infer(facts, DATA["rules"])
    if derived.get("electrical_path") == "yes":
        # Ask for the observation that can change the leading recommendation first.
        topics = (["clicks", "lights", "storage"] if facts["symptom"] == "click"
                  else ["lights", "storage"])
    elif derived.get("running_path") == "yes":
        topics = ["fuel"]
        configuration = facts["fuel_system"]
        if configuration in ("efi", "carb"):
            topics.append("efi_lamp" if configuration == "efi" else "cold")
    elif derived.get("kick_path") == "yes":
        topics = ["kick_feel"]
    elif derived.get("uncertain_start_path") == "yes":
        topics = ["lights"]
    else:
        return special("There is too little evidence to rank causes. Tell a mechanic what you observed and how you tried to start the bike.")
    for key in topics:
        if response := ask(key):
            return response

    derived, evidence, trace = infer(facts, DATA["rules"])
    observed = sum(facts.get(key) not in UNKNOWN for key in topics)
    results = []
    for cause, support in sorted(evidence.items(), key=lambda item: (-sum(item[1].values()), item[0])):
        points = sum(support.values())
        label, check = DATA["causes"][cause]
        confidence = "Strong" if points >= 5 else "Moderate" if points >= 3 else "Limited"
        results.append({"label": label, "check": check, "points": points,
                        "confidence": confidence, "why": [step for step in trace if step["conclusion"] == cause]})
    message = ("Use these possibilities to decide which checks to discuss with a mechanic."
               if results else "There is too little evidence to rank causes. Share your observations with a mechanic.")
    return {"status": "result", "history": previous, "variant": variant, "facts": derived,
            "message": message,
            "coverage": [observed, len(topics)], "results": results, "trace": trace,
            "sources": DATA["sources"]}
