# StartWise

**A local expert system that guides motorcycle and scooter starting diagnosis and ranks likely causes.**

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![JavaScript](https://img.shields.io/badge/JavaScript-vanilla-F7DF1E?logo=javascript&logoColor=black)](https://developer.mozilla.org/docs/Web/JavaScript)
[![HTML/CSS](https://img.shields.io/badge/UI-HTML%2FCSS-E34F26?logo=html5&logoColor=white)](public/)
[![SQLite](https://img.shields.io/badge/SQLite-stdlib-003B57?logo=sqlite&logoColor=white)](https://www.sqlite.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

Assignment project by [Arosh Wijesinghe](https://github.com/aroshwijesinghe), an AI undergraduate at the University of Moratuwa, Sri Lanka.

**Repository:** [github.com/aroshwijesinghe/StartWise-expert-system](https://github.com/aroshwijesinghe/StartWise-expert-system)

There is no hosted demo. The site binds to localhost; a recorded walkthrough is linked below.

---

## What it does

StartWise is a browser consultation for **motorcycle and scooter starting problems** (petrol and electric), with catalogue coverage aimed at Sri Lankan variants. The rider answers selectable questions — brand, model, manufacturing year, then symptoms — and a forward-chaining production-rule engine returns ranked causes.

Each result includes a **relative likelihood %** (the cause’s share of total evidence weight among the current alternatives; the shares sum to 100%), a practical **how to verify** check, and a **why this assumption?** explanation drawn from the rules that fired. Unknown answers continue the consultation without inventing equipment. Safety signs (leak, smoke, smell, or heat) stop ordinary troubleshooting and ask for professional help.

No third-party Python packages are required to run the consultation. The server binds to localhost only. This is an **advisory** tool for learning and triage with a mechanic. It does **not** certify a diagnosis or recommend part replacement. Likelihoods are provisional shares, not calibrated probabilities.

---

## Key features

1. **Defined expert domain** — petrol and electric starting and readiness faults, with safety stops.
2. **Adaptive consultation** — brand → version → year → fuel profile → symptom follow-ups (EFI, carburettor, or electric).
3. **Incomplete information** — “I don’t know” continues from observable evidence without inventing specs.
4. **Alternative solutions** — ranked causes, each with its own verification plan.
5. **Advisory certainty** — relative likelihood percentages that sum to 100% among ranked alternatives.
6. **Recommendations** — practical checks and safety escalation, not part-replacement advice.
7. **Heuristic knowledge** — clicks, lights, storage, controls, fuel, and post-washing timing.
8. **Explanations** — why this question, why each result, observed facts, fired rule IDs, priorities, agenda, and sources.

Editing an earlier answer from the history panel discards later answers and replays the path. Reloading the tab resumes from session storage. **Start over** clears the active consultation.

Agreed detail and provenance: [docs/requirements.md](docs/requirements.md).

---

## Tech stack

| Layer | Choice |
| --- | --- |
| Consultation server | Python 3.10+ standard library (`http.server`), localhost only |
| Inference | Forward-chaining production rules in `engine.py` (priority, then rule ID) |
| Knowledge | `knowledge.json` — questions, rules, causes, checks, sources |
| Catalogue | SQLite built at runtime from `data/bike_details.txt` (250 model/version rows) |
| UI | Vanilla HTML, CSS, and JavaScript in `public/` |
| Tests | `unittest` (standard library) |
| Optional recording | Playwright and ffmpeg, only for `scripts/record_demo.py` |

---

## Demo

A silent screen recording of the walkthrough (about 3–3.5 minutes, with a visible pointer) is in [`demos/startwise-demo.mp4`](demos/startwise-demo.mp4). The raw capture is [`demos/startwise-demo-raw.mp4`](demos/startwise-demo-raw.mp4). How the clips were produced: [demos/README.md](demos/README.md).

The page background asset is [`public/bg.jpg`](public/bg.jpg). There are no separate UI screenshots in the repository.

---

## Getting started

### Requirements

- **Python 3.10 or later** (standard library only for the app)
- A modern browser (Chrome, Edge, Firefox, Brave, Safari)

There is no `requirements.txt`. Third-party packages are not used to run the website.

### Start the server

From the project root:

```bash
python app.py
```

Then open **http://127.0.0.1:8000**. The console prints:

```text
StartWise at http://127.0.0.1:8000
```

If port 8000 is already in use:

```bash
python app.py --port 8001
```

Open `http://127.0.0.1:8001` instead. Press `Ctrl+C` to stop the server. Only one StartWise instance should bind a given port; on Windows, an address-already-in-use error means another process already holds it.

### Tests

From the project root (no extra packages):

```bash
python -m unittest -v
```

### Optional: record a new demo video

Recording is not required to use the website. Scripts need **Playwright** and **ffmpeg**.

1. Start the app: `python app.py`
2. Install Playwright for Python and its browsers
3. Run:

```bash
python scripts/record_demo.py
```

Output lands in `demos/`. Flow mapping helper: `python scripts/map_flows.py`.

---

## Using the consultation

1. Open the site in your browser.
2. Answer each question by selecting an option. **“I don’t know”** is available where relevant.
3. Change any earlier answer from the history panel to revise the path; later answers are discarded and the consultation replays.
4. At the end you get ranked assumptions, verification checks, rule-based explanations, and an engine trace for teaching and debugging.
5. **Start over** clears the active consultation. Reloading the tab resumes from session storage.

### Try these flows

1. **Unknown bike / clicking** — unknown brand and fuel system → electric start → clicking. Compare ranked checks and the rule agenda.
2. **Yamaha FZ V2 (EFI)** — confirm the listed variant; EFI follow-ups appear. Use “Why this assumption?” and the rule trace.
3. **Yamaha Ray ZR 113 (carburettor)** — cold-start / mixture path; change symptom or model match and watch the path revise.
4. **Kick start / no movement** — lever feel question; with starting method unknown, the system stays on supported observations only.

Synthetic demos and catalogue rows are for verification. Rules without a source are provisional and need local mechanic review.

---

## Project structure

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

## Architecture

- **UI** — responsive browser client talks to a JSON API; answers stay in tab-local session storage.
- **Knowledge base** — versioned rules and text in `knowledge.json`; bike equipment from the SQLite catalogue.
- **Inference** — forward chaining: match rules → agenda by priority (rule ID breaks ties) → fire once per evaluation.
- **Certainty** — each cause’s share of total evidence weight among ranked alternatives, shown as relative likelihood percentages.
- **Catalogue** — an exact variant plus rider confirmation is required before catalogue fuel or equipment is reused. Ambiguous or unknown bikes ask for clarification.

Full mapping for the expert-systems course: [docs/architecture.md](docs/architecture.md).

---

## Documented results

From [docs/verification.md](docs/verification.md) (2 December 2026). These figures are the recorded verification log, not a new benchmark:

- `python -m unittest -v`: **18 tests passed**, including a complete consultation for each of the **250** imported catalogue rows.
- Coverage called out in that log: ambiguous fuel systems, unknown and out-of-range years, unknown bike, EFI / carburettor follow-up isolation, revised evidence, electrical and kick-start inference, moisture timing, electric-drive isolation, relative-likelihood ranking, HTTP consultation, and exclusive server binding.
- Browser checks in Brave at `http://127.0.0.1:8000` covered unknown-bike clicking, Yamaha FZ V2 (EFI), Ray ZR 113 (carburettor), and a stuck kick lever. Year ambiguity, rain/washing, and electric paths were covered by the automated tests.

The supplied table has **250 model/version rows** across seven brand labels (Honda, Yamaha, Bajaj, TVS, Suzuki, Hero, and legacy Hero Honda). See [docs/requirements.md](docs/requirements.md).

---

## API (local)

| Method | Path | Purpose |
| --- | --- | --- |
| `GET` | `/` | Consultation UI |
| `GET` | `/app.js`, `/style.css`, `/bg.jpg` | Static assets |
| `GET` | `/catalogue-source.txt` | Source bike table text |
| `POST` | `/api/consult` | JSON body: current answer map → next question or ranked results |

```bash
curl -s -X POST http://127.0.0.1:8000/api/consult \
  -H "Content-Type: application/json" \
  -d '{"brand":"unknown"}'
```

On Windows `cmd`, use `^` for line continuations and escaped quotes in the JSON body.

---

## Documentation

| Document | Contents |
| --- | --- |
| [docs/README.md](docs/README.md) | Doc folder index |
| [docs/requirements.md](docs/requirements.md) | Agreed requirements, eight features, research links |
| [docs/architecture.md](docs/architecture.md) | Expert-system component mapping |
| [docs/verification.md](docs/verification.md) | Test and browser verification log |
| [demos/README.md](demos/README.md) | Demo videos and how they were produced |

---

## License

Released under the [MIT License](LICENSE). Copyright (c) 2026 Arosh Wijesinghe.

Educational demonstration for an expert-systems assignment. Diagnostic weights are **provisional**. Always prefer the vehicle’s manual and a qualified motorcycle mechanic for real faults. Safety signs (leaks, smoke, smell, heat) stop ordinary troubleshooting and escalate to professional help.
