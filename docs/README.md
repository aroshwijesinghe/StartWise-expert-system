# StartWise documentation

Course and delivery notes for the StartWise motorcycle starting expert system.

## Quick start

From the repository root. Use `python` on Windows, `py -3` if `python` is not recognized, or `python3` when `python` is not installed:

```bash
python app.py
```

Open **http://127.0.0.1:8000**. Clone, catalogue, tests, and Windows notes are in the root [README.md](../README.md) under **How to run**.

## Documents in this folder

| File | What it covers |
| --- | --- |
| [requirements.md](requirements.md) | Agreed product requirements (2 Dec 2026): identification, diagnostic consultation, eight assignment features, provenance links, delivery checklist |
| [architecture.md](architecture.md) | IT 3610-style mapping: UI, knowledge base, inference engine, working memory, conflict resolution, explanations, certainty policy |
| [verification.md](verification.md) | Automated test results and browser verification notes for the same date |

## Related folders

- [`../public/`](../public/) — browser UI served by `app.py`
- [`../data/`](../data/) — bike catalogue source text and corroboration JSON
- [`../demos/`](../demos/) — walkthrough videos ([demos README](../demos/README.md))
- [`../scripts/`](../scripts/) — optional Playwright recording helpers

## Certainty policy (summary)

Ranked causes show **relative likelihood percentages** that sum to 100% among the current alternatives. Each percentage is that cause’s share of total evidence weight. These are advisory shares, not calibrated probabilities, and remain provisional until reviewed by a qualified mechanic.
