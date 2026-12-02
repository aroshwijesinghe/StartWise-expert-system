# StartWise

StartWise is a local expert-system website for investigating **motorcycle and scooter starting problems**. It guides the rider through selectable questions (brand → model → year → symptoms), then ranks possible causes with relative likelihood percentages, verification checks, and rule-based explanations.

No third-party Python packages are required to run the consultation. The server binds to localhost only.

**Repository:** [github.com/aroshwijesinghe/StartWise-expert-system](https://github.com/aroshwijesinghe/StartWise-expert-system)

---

## How to run the website

### Requirements

- **Python 3.10 or later** (standard library only for the app)
- A modern browser (Chrome, Edge, Firefox, Brave, Safari)

### Start the server

From the project root:

```bash
python app.py
```

Then open:

**http://127.0.0.1:8000**

You should see a console line like:

```text
StartWise at http://127.0.0.1:8000
```

### If port 8000 is already in use

```bash
python app.py --port 8001
```

Open `http://127.0.0.1:8001` instead.

### Stop the server

Press `Ctrl+C` in the terminal.

### Windows note

Only one StartWise instance should bind a given port. If you see an address-already-in-use error, stop the other process or choose another `--port`.

---

## Using the consultation

1. Open the site in your browser.
2. Answer each question by selecting an option. **“I don’t know”** is available where relevant.
3. Change any earlier answer from the history panel to revise the path; later answers are discarded and the consultation replays.
4. At the end you get:
   - Ranked assumptions with **relative likelihood %** (sum to 100% among alternatives)
   - Practical **how to verify** checks per cause
   - **Why this assumption?** explanations from fired rules
   - An engine/rule trace for teaching and debugging
5. **Start over** clears the active consultation. Reloading the tab resumes from session storage.

This is an **advisory** tool for learning and triage discussion with a mechanic. It does **not** certify a diagnosis or recommend part replacement.

---

## Project layout

| Path | Role |
| --- | --- |
| `app.py` | Local HTTP server (static UI + `POST /api/consult`) |
| `advisor.py` | Consultation control: questions, catalogue use, assessment |
| `engine.py` | Forward-chaining production-rule inference engine |
| `catalogue.py` | SQLite import and brand/model/year lookups |
| `knowledge.json` | Questions, rules, causes, checks, sources |
| `public/` | Website (`index.html`, `app.js`, `style.css`, `bg.jpg`) |
| `data/bike_details.txt` | Source bike table (250 model/version rows) |
| `data/catalogue_sources.json` | Narrow official-source corroboration |
| `data/catalogue.sqlite3` | Generated at runtime (not required in git) |
| `docs/` | Requirements, architecture, verification notes |
| `demos/` | Recorded walkthrough videos |
| `scripts/` | Optional demo-recording helpers (Playwright) |
| `test_*.py` | Unit and flow regression tests |

---

## Architecture (short)

- **UI** — responsive browser client talks to a JSON API; answers stay in tab-local session storage.
- **Knowledge base** — versioned rules and text in `knowledge.json`; bike equipment from SQLite catalogue.
- **Inference** — forward chaining: match rules → agenda by priority (rule ID breaks ties) → fire once per evaluation.
- **Certainty** — each cause’s share of total evidence weight among ranked alternatives, shown as relative likelihood percentages. Provisional advisory shares, **not** calibrated probabilities.
- **Catalogue** — exact variant + rider confirmation required before catalogue fuel/equipment is reused. Ambiguous or unknown bikes ask for clarification.

Full mapping for the expert-systems course: [docs/architecture.md](docs/architecture.md).

---

## Features (assignment)

1. Defined expert domain — petrol/EV starting and readiness faults, with safety stops  
2. Adaptive consultation — brand → version → year → fuel profile → symptom follow-ups  
3. Incomplete information — unknown answers continue without inventing specs  
4. Alternative solutions — ranked causes with separate verification plans  
5. Advisory certainty — relative likelihood percentages summing to 100%  
6. Recommendations — practical checks and safety escalation  
7. Heuristic knowledge — clicks, lights, storage, controls, fuel, post-washing timing  
8. Explanations — why this question / result, facts, rule IDs, priorities, agenda, sources  

Agreed detail and provenance: [docs/requirements.md](docs/requirements.md).

---

## Try these flows

1. **Unknown bike / clicking** — unknown brand and fuel system → electric start → clicking. Compare ranked checks and the rule agenda.  
2. **Yamaha FZ V2 (EFI)** — confirm the listed variant; EFI follow-ups appear. Use “Why this assumption?” and the rule trace.  
3. **Yamaha Ray ZR 113 (carburettor)** — cold-start / mixture path; change symptom or model match and watch the path revise.  
4. **Kick start / no movement** — lever feel question; with starting method unknown, the system stays on supported observations only.

Synthetic demos and catalogue rows are for verification. Rules without a source are provisional and need local mechanic review.

A silent screen recording of the walkthrough is in [`demos/startwise-demo.mp4`](demos/startwise-demo.mp4).

---

## Tests

From the project root (no extra packages):

```bash
python -m unittest -v
```

Coverage includes inference, HTTP server binding, catalogue import (all 250 rows), ambiguous fuels, EFI/carb/EV isolation, and complete consultation flows.

Verification notes: [docs/verification.md](docs/verification.md).

---

## Optional: record a new demo video

Recording scripts need **Playwright** and **ffmpeg** (not required to run the website).

1. Start the app: `python app.py`  
2. Install Playwright for Python and browsers as needed  
3. Run:

```bash
python scripts/record_demo.py
```

Output lands in `demos/`. Flow mapping helper: `python scripts/map_flows.py`.

---

## API (local)

| Method | Path | Purpose |
| --- | --- | --- |
| `GET` | `/` | Consultation UI |
| `GET` | `/app.js`, `/style.css`, `/bg.jpg` | Static assets |
| `GET` | `/catalogue-source.txt` | Source bike table text |
| `POST` | `/api/consult` | JSON body: current answer map → next question or ranked results |

Example:

```bash
curl -s -X POST http://127.0.0.1:8000/api/consult ^
  -H "Content-Type: application/json" ^
  -d "{\"brand\":\"unknown\"}"
```

(On macOS/Linux use `\` line continuations and the same JSON.)

---

## Documentation index

| Document | Contents |
| --- | --- |
| [docs/README.md](docs/README.md) | Doc folder index |
| [docs/requirements.md](docs/requirements.md) | Agreed requirements, eight features, research links |
| [docs/architecture.md](docs/architecture.md) | Expert-system component mapping |
| [docs/verification.md](docs/verification.md) | Test and browser verification log |
| [demos/README.md](demos/README.md) | Demo videos and how they were produced |

---

## Licence and disclaimer

Educational demonstration for an expert-systems assignment. Diagnostic weights are **provisional**. Always prefer the vehicle’s manual and a qualified motorcycle mechanic for real faults. Safety signs (leaks, smoke, smell, heat) stop ordinary troubleshooting and escalate to professional help.
