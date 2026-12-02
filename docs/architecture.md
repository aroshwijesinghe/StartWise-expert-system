# StartWise architecture (IT 3610 mapping)

StartWise separates domain knowledge from problem-solving control so rules can be maintained without rewriting the consultation UI or HTTP layer.

| Lecture component | StartWise location | Role |
| --- | --- | --- |
| User interface | `public/index.html`, `public/app.js`, `public/style.css` | Guided consultation, selectable answers, ranked recommendations, relative likelihood %, reasoning panel, explanations. |
| Knowledge base | `knowledge.json` (+ SQLite catalogue via `catalogue.py`) | Questions, IF–THEN production rules, causes, verification checks, sources, certainty policy text. |
| Inference engine | `engine.py` | Forward chaining over working memory; matches conditions, builds an agenda, fires one rule at a time. |
| Consultation / working memory | `advisor.py` + `facts` in `engine.infer` | Current answers, unknown values, catalogue-derived equipment, and inferred path facts stay separate from the static KB. |
| Conflict resolution | `engine.py` agenda sort | Highest `priority` (salience) first; rule ID breaks ties. Deferred candidates appear as `alternatives` on each trace step. |
| Explanation facility | `trace` from `engine.infer`, shown in the UI | Fired rule IDs, matched facts, priorities, agenda rivals, sources, and per-cause “Why this result?” text. |

## Reasoning strategy

1. Brand → model → year → match establishes (or leaves unknown) equipment.
2. Fuel system is reused from the catalogue when justified; otherwise the rider is asked (EFI / carburettor / electric, then EFI label if unknown).
3. Symptoms and follow-ups are chosen from the first inference pass (path facts such as `electrical_path`). Starting-checklist questions are not asked.
4. A second full infer produces ranked causes: each evidence group contributes its strongest weight; causes are shown as relative likelihood percentages that sum to 100%.

Carburettor, EFI, and electric behaviour share one rule list; fuel- and path-conditioned rules act as logical rule bases without separate files.

## Certainty

Each ranked cause’s percentage is its share of total evidence weight among the current alternatives. These are advisory relative likelihoods, not calibrated probabilities.
