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

## How to run

### Prerequisites

- **Python 3.10 or later.** The server, catalogue, and tests use the standard library only (`http.server`, `sqlite3`, `unittest`). This repository does not pin a patch release and has no `requirements.txt`, `pyproject.toml`, or other app dependency file.
- **Git**, to clone the repository.
- A current browser (Chrome, Edge, Firefox, Brave, or Safari).

No environment variables, API keys, or separate database server are required. Re-recording the demo video is optional and needs Playwright and ffmpeg (below).

### 1. Clone

```bash
git clone https://github.com/aroshwijesinghe/StartWise-expert-system.git
cd StartWise-expert-system
```

Those commands are the same in Windows Command Prompt, PowerShell, and Git Bash.

### 2. Install dependencies

Nothing to install for the website or the tests. `app.py`, `advisor.py`, `engine.py`, and `catalogue.py` do not import third-party packages, so there is no virtual environment to create or activate.

### 3. Environment variables

None. There is no `.env` file, and the program does not read environment variables.

### 4. Catalogue database

No manual setup. The first time the server or the tests load the catalogue, `catalogue.py` creates `data/catalogue.sqlite3` from `data/bike_details.txt` and `data/catalogue_sources.json` (250 model/version rows). It rebuilds that file when those sources change. The database is listed in `.gitignore`.

### 5. Start the server

From the repository folder:

```bash
python app.py
```

The console prints:

```text
StartWise at http://127.0.0.1:8000
```

Open **http://127.0.0.1:8000**. The heading is **Bike won’t start?** The panel shows **Loading consultation…** until the page script loads, then the first question: **What is your motorcycle’s brand?** The process listens on `127.0.0.1` only. Leave the terminal open while you use the site. Press `Ctrl+C` to stop it.

You can start `app.py` from another working directory; paths are taken from the script file. Run the tests from the repository root (next section).

If port 8000 is already in use, the process exits with an address-already-in-use error (`OSError`). Pick another port and open that URL:

```bash
python app.py --port 8001
```

Open **http://127.0.0.1:8001**. A second StartWise process cannot share a port. On Windows the server sets `SO_EXCLUSIVEADDRUSE` so two instances cannot bind the same port.

On Linux or macOS, if `python` is not installed, use `python3` in place of `python` (including the test command). Windows command differences are under **Windows** below.

### 6. Tests

From the repository root:

```bash
python -m unittest -v
```

`unittest` discovers `test_*.py` in the current directory. The suite covers catalogue import, inference, HTTP consultation, and a complete consultation for each imported catalogue row. Run the command in the repository root; from any other folder it reports that no tests ran.

### Windows

- Clone, `cd`, and `python app.py` are the same in Command Prompt, PowerShell, and Git Bash.
- If `python` is not recognized, use the Python launcher: `py -3 app.py` and `py -3 -m unittest -v`.
- There is no virtual environment, so there is no `.venv\Scripts\activate` step.
- Stop the server with `Ctrl+C`.
- An address-already-in-use error means some other process already holds that port. Use `--port` as above.

### Optional: record a new demo video

Recording is not required to use the website. `scripts/record_demo.py` imports Playwright and runs ffmpeg. It always opens `http://127.0.0.1:8000`, so the server must already be running on port 8000.

1. Start the app with `python app.py`.
2. Install Playwright for Python and a browser, and put `ffmpeg` on `PATH`. On Windows, if `ffmpeg` is not on `PATH`, the script also looks for `ffmpeg.exe` under your WinGet packages folder, `C:\ffmpeg`, and `C:\Program Files`.
3. Record:

```bash
python scripts/record_demo.py
```

The default `--channel` is `msedge` (installed Microsoft Edge). For Playwright’s bundled Chromium, pass an empty channel:

```bash
python scripts/record_demo.py --channel ""
```

Files are written in `demos/` (`startwise-demo-raw.mp4` and `startwise-demo.mp4`). To print the consultation sequences the recorder follows:

```bash
python scripts/map_flows.py
```

### Troubleshooting

- **`python` is not recognized or not found.** On Windows use `py -3`. On Linux or macOS use `python3`. The interpreter must be 3.10 or later.
- **Address already in use.** Stop the program that holds the port, or run `python app.py --port 8001` and open that port in the browser.
- **The page says it could not continue** and mentions `python app.py` and `http://127.0.0.1:8000`. Questions are loaded with `POST /api/consult`. Open the `http://127.0.0.1:<port>` address the server printed. Opening `public/index.html` as a file does not start the API. If you chose a port other than 8000, use that port in the address bar; the message in the page still names port 8000.
- **`Ran 0 tests`.** `python -m unittest -v` was not run from the repository root.
- **Demo recording fails immediately.** Playwright is not installed, `ffmpeg` was not found (`ffmpeg not found. Install Gyan.FFmpeg or add ffmpeg to PATH.`), the server is not on port 8000, or Edge is not installed while `--channel` is still `msedge`.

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

On Windows `cmd`, use `^` for line continuations and escaped quotes in the JSON body. In PowerShell, `curl` is an alias of `Invoke-WebRequest`; use `curl.exe` for this request.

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
