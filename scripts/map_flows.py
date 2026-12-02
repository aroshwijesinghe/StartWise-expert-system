import json
from advisor import consult


def walk(demo):
    answers = {}
    sequence = []
    for _ in range(40):
        result = consult(answers)
        question = result.get("question")
        if not question:
            sequence.append({
                "stage": "result",
                "results": [
                    {
                        "label": item["label"],
                        "likelihood": item.get("likelihood"),
                        "check": item.get("check"),
                    }
                    for item in result["results"]
                ],
                "unknowns": result.get("unknowns"),
                "message": result.get("message"),
            })
            break
        options = question["options"]
        values = [value for value, _ in options]
        choice = demo.get(question["id"])
        if choice is None:
            choice = "unknown" if "unknown" in values else values[0]
        if question["id"] == "year" and choice not in values:
            for value, label in options:
                if "2017" in str(label) or value == "2017":
                    choice = value
                    break
        if question["id"] == "model" and choice not in values:
            for value, label in options:
                if "FZ V2" in str(label) or value == "fzv2":
                    choice = value
                    break
        label = dict(options).get(choice, choice)
        sequence.append({
            "id": question["id"],
            "prompt": (
                question.get("prompt")
                or question.get("text")
                or question.get("title")
                or question.get("label")
                or question["id"]
            ),
            "choice": choice,
            "label": label,
            "option_count": len(options),
        })
        answers[question["id"]] = choice
    return sequence


unknown = walk({
    "brand": "unknown",
    "model": "unknown",
    "year": "unknown",
    "match": "unknown",
    "fuel_system": "unknown",
    "fuel_mark": "unknown",
    "hazard": "no",
    "starter": "electric",
    "symptom": "click",
    "clicks": "rapid",
    "lights": "unknown",
    "storage": "yes",
    "kill_switch": "unknown",
    "terminals": "unknown",
    "battery_test": "unknown",
    "wet_exposure": "unknown",
})

fz = walk({
    "brand": "Yamaha",
    "model": "fzv2",
    "year": "2017",
    "match": "yes",
    "hazard": "no",
    "starter": "electric",
    "symptom": "crank",
    "fuel": "present",
    "efi_lamp": "on",
})

print("UNKNOWN")
print(json.dumps(unknown, indent=2))
print("\nFZ")
print(json.dumps(fz, indent=2))
