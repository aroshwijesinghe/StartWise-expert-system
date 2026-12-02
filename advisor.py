"""Catalogue lookup and guided consultation."""
import json
from pathlib import Path
from datetime import datetime
from catalogue import catalogue as table_catalogue
from engine import infer

DATA = json.loads(Path(__file__).with_name("knowledge.json").read_text(encoding="utf-8"))
UNKNOWN = ("unknown", "other", None)


def catalogue(brand):
    models = table_catalogue(brand)
    # Preserve previously supported exact local listings and saved sessions.
    for identifier, maker, label, kind, fuel, starting, source in DATA["variants"]:
        if maker == brand:
            models[identifier] = dict(id=identifier, brand=maker, label=label, kind=kind,
                fuel=fuel, fuels=[fuel] if fuel else ["carb", "efi"], starting=starting,
                reference=DATA["sources"][source], period="Local listed version; year range unverified",
                year_from=None, year_to=None, verification="Source-linked local specification; year applicability unverified")
    return models


def _consult(answers):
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
                "history": previous, "variant": variant, "facts": facts.copy()}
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
            variant = {**row}
            current_year = datetime.now().year
            first = row["year_from"] or 1960
            last = min(row["year_to"] or current_year, current_year)
            years = [(str(y), str(y)) for y in range(last, first - 1, -1)]
            years += [("other", "My manufacturing year is outside this range"), ("unknown", "I don’t know the manufacturing year")]
            if response := ask("year", "What is the manufacturing year?",
                               "Use the manufacturing year, not Sri Lankan registration year. Listed period: " + row["period"], years):
                return response
            if response := ask("match"):
                return response
            if facts["match"] != "yes":
                variant = None

    catalogued_fuel = variant and variant["fuel"] and facts.get("year") not in UNKNOWN
    if catalogued_fuel:
        facts["fuel_system"] = variant["fuel"]
        facts["fuel_basis"] = "catalogue"
    else:
        if response := ask("fuel_system"):
            return response
        facts["fuel_basis"] = "rider" if facts["fuel_system"] != "unknown" else "unknown"
        if facts["fuel_system"] == "unknown":
            if response := ask("fuel_mark"):
                return response
            if facts["fuel_mark"] == "yes":
                facts["fuel_system"] = "efi"
                facts["fuel_basis"] = "observed_label"

    if response := ask("hazard"):
        return response
    if facts["hazard"] == "yes":
        return special("Stop starting attempts and seek professional assistance. Mention the leak, smoke, smell, or heat you observed.")
    if facts["fuel_system"] == "electric":
        topics = ["ev_symptom", "ev_charge", "ev_warning", "start_sequence"]
        for key in topics:
            if response := ask(key):
                return response
        return assessment(facts, previous, variant, topics)

    starter_prompt, starter_reason, starter_options = DATA["questions"]["starter"]
    if variant and facts.get("year") not in UNKNOWN and variant["starting"] == "electric":
        # Let a rider's direct observation override an incorrect variant match.
        starter_reason += " The matched reference lists an electric starter."
    if response := ask("starter", starter_prompt, starter_reason, starter_options):
        return response
    if facts["starter"] == "unknown":
        facts["documented_starter"] = (
            "electric" if variant and facts.get("year") not in UNKNOWN and variant["starting"] == "electric" else "unknown"
        )
    if response := ask("symptom"):
        return response
    if facts["symptom"] == "wet":
        if response := ask("wet_symptom", "After the rain or washing, how did the engine respond?",
                           "Water exposure and engine response are separate observations.",
                           [choice for choice in DATA["questions"]["symptom"][2] if choice[0] != "wet"]):
            return response
        facts["symptom"] = facts["wet_symptom"]
        facts["wet_exposure"] = "yes"

    derived, _, _ = infer(facts, DATA["rules"])
    if derived.get("electrical_path") == "yes":
        # Ask for the observation that can change the leading recommendation first.
        topics = (["clicks", "lights", "storage"] if facts["symptom"] == "click"
                  else ["lights", "storage"])
        topics += ["kill_switch", "start_sequence", "terminals", "battery_test"]
    elif derived.get("running_path") == "yes":
        topics = ["fuel"]
        configuration = facts["fuel_system"]
        if configuration in ("efi", "carb"):
            topics.append("efi_lamp" if configuration == "efi" else "cold")
        topics += ["kill_switch", "start_sequence"]
        if configuration == "carb":
            topics.append("fuel_valve")
            if answers.get("cold") == "yes":
                topics.append("choke")
    elif derived.get("kick_path") == "yes":
        topics = ["kick_feel"]
    elif derived.get("uncertain_start_path") == "yes":
        topics = ["lights"]
    else:
        topics = []
    if facts.get("wet_exposure") != "yes":
        topics.append("wet_exposure")
    for key in topics:
        if response := ask(key):
            return response

    if facts.get("wet_exposure") in ("yes", "rain", "wash"):
        if response := ask("wet_timing"):
            return response
        topics.append("wet_timing")
    return assessment(facts, previous, variant, topics)


def assessment(facts, previous, variant, topics):
    derived, evidence, trace = infer(facts, DATA["rules"])
    observed = sum(facts.get(key) not in UNKNOWN for key in topics)
    results = []
    for cause, support in sorted(evidence.items(), key=lambda item: (-sum(item[1].values()), item[0])):
        points = sum(support.values())
        label, check = DATA["causes"][cause]
        confidence = "Strong" if points >= 5 else "Moderate" if points >= 3 else "Limited"
        results.append({"id": cause, "label": label, "check": check, "points": points,
                        "verification": DATA["checks"][cause],
                        "confidence": confidence, "why": [step for step in trace if step["conclusion"] == cause]})
    message = ("Use these possibilities to decide which checks to discuss with a mechanic."
               if results else "There is too little evidence to rank causes. Share your observations with a mechanic.")
    return {"status": "result", "history": previous, "variant": variant, "facts": derived,
            "message": message,
            "coverage": [observed, len(topics)], "results": results, "trace": trace,
            "sources": DATA["sources"]}


def consult(answers):
    """Replay observations, then describe progress and a rider-reported check outcome."""
    data = _consult(answers)
    question_id = data.get("question", {}).get("id")
    bike_questions = {"brand", "model", "year", "match", "fuel_system", "fuel_mark"}
    symptom_questions = {"hazard", "starter", "symptom", "wet_symptom", "ev_symptom"}
    stage = (0 if question_id in bike_questions else
             1 if question_id in symptom_questions else 2 if question_id else 3)
    data["progress"] = {"stage": stage, "answered": len(data["history"]),
                        "labels": ["Your bike", "Starting symptoms", "Diagnostic checks", "Assessment"]}
    data["answers"] = {step["id"]: answers[step["id"]] for step in data["history"]}
    data["profile"] = {"fuel": data.get("facts", {}).get("fuel_system", "unknown"),
                       "basis": data.get("facts", {}).get("fuel_basis", "unknown")}
    if not question_id:
        data["unknowns"] = [step["prompt"] for step in data["history"]
                            if answers[step["id"]] in UNKNOWN]
        data["outcome"] = None
        cause = answers.get("checked_cause")
        outcome = answers.get("check_outcome")
        if cause or outcome:
            if cause not in {item["id"] for item in data["results"]}:
                raise ValueError("Select a check from the current assessment.")
            messages = {
                "resolved": "You reported that normal starting returned after this check. This supports the check’s relevance, but does not certify a component diagnosis.",
                "persists": "You reported that the problem remains. The cause is still unconfirmed; share the assessment and completed check with a mechanic.",
                "unknown": "The check has not verified the cause. Keep this assessment as a record of the observations available.",
            }
            if outcome not in messages:
                raise ValueError("Choose a valid check outcome.")
            data["outcome"] = {"cause": cause, "value": outcome, "message": messages[outcome]}
            data["answers"].update(checked_cause=cause, check_outcome=outcome)
    return data
