# StartWise

StartWise is a local website for investigating starting problems in petrol motorcycles and scooters. It starts by asking for a brand and provides selectable answers throughout.

Run `python app.py` using Python 3.10 or later, then open [StartWise](http://127.0.0.1:8000). No packages or network connection are required to run the consultation. Use `python app.py --port 8001` if port 8000 is in use.

## Architecture

- The responsive browser interface sends the current answer set to a local JSON endpoint. Revising any answer discards later answers and replays the consultation.
- Python loads the versioned knowledge in `knowledge.json`. SQLite imports all 250 rows of the supplied bike table and performs parameterized brand lookups. The reproducible database is generated at data/catalogue.sqlite3; source data and corroboration are tracked in data/. An exact variant and rider confirmation are required before catalogue equipment is used.
- The consultation controller chooses questions from the inferred diagnostic path and known equipment. Brand, fuel system, method used for this attempt, and symptoms are independent inputs.
- The forward-chaining engine matches rules against working memory, forms an agenda, then fires the highest priority rule. Rule ID resolves priority ties. Each rule fires once per consultation evaluation. Derived facts can activate further rules.
- Each cause gets the strongest applicable weight from each evidence group. Ranked causes are shown as relative likelihood percentages that sum to 100% among the alternatives. These are provisional advisory shares, not calibrated probabilities. Evidence coverage separately counts answered follow-up observations.
- The browser keeps answers in tab-local session storage. Reloading resumes; Start over clears the active consultation. The server binds to localhost for the demo.

## Assignment demonstration

1. Start with an unknown brand, unknown fuel system, then choose electric start and clicking. The unknown answers remain visible. Compare the suggested checks and inspect the rule agenda.
2. Load the Yamaha FZ V2 example. Confirmed EFI makes the EFI indicator question relevant. Use “Why this result?” and the rule trace to inspect evidence.
3. Load the Ray ZR 113 example to see the carburettor-specific cold-start question. Change the symptom or model match and follow the revised path.
4. Select kick start and no engine movement to see the lever question. With the starting method unknown, the system uses only observations it can support or reports insufficient evidence.

These flows cover narrow scope, adaptive questions, incomplete information, alternatives, advisory certainty, recommendations, heuristics and explanations. Synthetic demos are for verification. Catalogue specifications cite their exact listed variants. Rules with no source are provisional and need local mechanic review. The linked Honda troubleshooting chapter offers general reference guidance for its documented model and does not certify its use across all bikes.

The implementation uses an independent Python production-rule engine. The lecture's separate shell exercise should document installing and trying a shell such as [CLIPS](https://www.clipsrules.net/). CLIPS provides an agenda and salience. SWI-Prolog provides goal-driven rules and an HTTP stack. The local Python approach keeps the current demonstration dependency-free and makes the agenda visible.

## Agreed requirements and catalogue

See [docs/requirements.md](docs/requirements.md) for the eight assignment features, source provenance, provisional certainty policy and verification checklist. Select brand, model/version and manufacturing year, then confirm the match. Single fuel-system entries are reused; ambiguous, unknown or out-of-range selections ask for clarification. Rain/washing is a separate observation and cannot prove a spark-plug fault. Electric bikes use a separate readiness branch.

Run `python -m unittest -v` for the regression suite, including every imported model. The four synthetic demos provide reproducible unknown-bike, EFI, carburettor and kick-start assessments. They are not observations from your own bike.
