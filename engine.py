"""Forward-chaining production rules with salience and an evidence trace."""


def infer(observations, rules):
    facts = observations.copy()
    evidence, trace, fired = {}, [], set()
    ordered = sorted(rules, key=lambda rule: (-rule[1], rule[0]))

    def matches(conditions):
        return all(facts.get(key) in (value if isinstance(value, list) else [value])
                   for key, value in conditions.items())

    while True:
        agenda = [rule for rule in ordered if rule[0] not in fired and matches(rule[2])]
        if not agenda:
            break
        identifier, priority, conditions, conclusion, group, weight, why, source = agenda[0]
        fired.add(identifier)
        if group is None:
            facts[conclusion] = "yes"
        else:
            support = evidence.setdefault(conclusion, {})
            support[group] = max(weight, support.get(group, 0))
        trace.append({"id": identifier, "priority": priority, "conclusion": conclusion,
                      "why": why, "source": source, "weight": weight,
                      "heuristic": group is not None and weight > 0,
                      "evidence": {key: facts[key] for key in conditions},
                      "alternatives": [rule[0] for rule in agenda[1:]]})
    return facts, evidence, trace
