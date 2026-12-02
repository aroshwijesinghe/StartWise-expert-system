# Verification — 2 December 2026

## Automated

`python -m unittest -v`: 18 tests passed. The catalogue test includes a complete consultation for each of the 250 imported entries. Coverage includes ambiguous fuel systems, unknown and out-of-range years, unknown bike, EFI/carburettor follow-up isolation, revised evidence, electrical and kick-start inference, moisture timing, EV isolation, reported outcome validation, HTTP consultation and exclusive server binding.

`node --check public/app.js` and `git diff --check`: passed.

## Browser

Verified in Brave at `http://127.0.0.1:8000` using native computer-use controls because the browser connector was unavailable.

- Manually selected Yamaha, opened the imported model selector, selected Yamaha FZ V2, selected 2017 and confirmed the version. The next question was the safety observation; no duplicate fuel-system question appeared. The profile displayed EFI with provisional model-year applicability.
- Ran the four clearly labelled synthetic demo consultations through the browser controls:
  - Unknown bike / rapid clicking: unknown fuel remained unknown; battery led with Moderate evidence, with starter circuit and battery connections as alternatives.
  - EFI FZ V2: fuel delivery/engine management led with Moderate evidence and ignition remained an alternative.
  - Carburettor Ray ZR 113: cold-start/mixture led with Moderate evidence; fuel delivery and ignition remained alternatives.
  - Unknown bike / stuck kick lever: kick mechanism/engine turning issue with Moderate evidence.
- Expanded “Why this result?” for the unknown-bike battery result and observed R04, R06 and R07 with their supporting reasons.
- Visually inspected brand, year and assessment screens. Collapsed catalogue details keep selectable answers closer to the question while preserving source access.

The four diagnostic browser checks used synthetic presets, not manual entry of every answer. Year ambiguity, rain/washing and EV paths were covered by automated tests. Mobile layout, physical motorcycle diagnosis and mechanic validation were not established by these checks.

## Sources and certainty

See [requirements.md](requirements.md) for the eight feature demonstrations and linked research. Imported periods remain approximate. Only specifically corroborated fields are labelled as such; the full supplied table is not independently verified. Diagnostic weights remain provisional.
