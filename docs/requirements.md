# StartWise agreed requirements

Recorded 2 December 2026. Continue the current checkout and preserve existing work.

## Purpose and interface

StartWise is a Sri Lankan motorcycle starting-problem expert system. Keep the light, cool-blue frosted-glass website, Python backend, SQLite catalogue and independent forward-chaining production-rule engine. All consultation inputs must be selectable, with an unknown/not-applicable route where relevant. No free-text mechanical knowledge is required.

## Motorcycle identification

1. Ask for brand first, including legacy Hero Honda, Other and I don’t know.
2. Offer model/version choices from the supplied bike table after brand selection.
3. Ask for manufacturing year, not Sri Lankan registration year. Preserve approximate generation periods, open-ended dates and market-dependent notes from the table.
4. Confirm that the selected version matches the bike. Reuse its single listed fuel system when the selected year fits. Do not ask the same fuel question again.
5. Ask about EFI, carburettor or electric drive if the model/year is unknown, outside the listed period, rejected or ambiguous. An absent EFI marking does not establish a carburettor.
6. Keep model identity, reported fuel system, catalogue evidence and starting method used as separate facts. Unknown equipment must remain unknown. Do not infer equipment from brand alone.
7. Use source-linked, confirmed variant facts for relevant follow-ups. Table-only facts may guide a provisional profile but must remain visibly unverified. A current distributor listing does not verify an entire historical manufacturing range.

The supplied `data/bike_details.txt` is preserved as source data and imported into SQLite. It contains 250 model/version rows across seven brand labels. `data/catalogue_sources.json` adds narrowly scoped corroboration from official sources. Preserve existing source-linked local variants as additional choices. A runtime SQLite database is generated reproducibly from these files; no personal consultation data is stored in it.

## Diagnostic consultation

After identification, collect safety observations, the method used and the actual starting response. Cover silent/no rotation, clicking, slow rotation, cranking without starting, starts then stops, kick-start problems, and electric-drive readiness problems. Choose follow-ups based on the inferred path and established fuel system.

Include “The problem started after rain or washing the bike” in the starting-attempt choices. Ask how the engine responded next; also offer a separate rain/washing observation on other petrol paths. Moisture near a spark-plug cap or connector is a possible cause, not proof. Ask whether the problem began after getting wet. Do not assert that drying a spark plug will always fix it, and do not apply spark-plug rules to electric vehicles.

Return ranked alternative causes, evidence bands, practical next checks for each alternative and reasons derived from fired rules. Show unresolved observations. Avoid replacement advice or numerical diagnostic probabilities unsupported by validation. Safety signs take priority over ordinary troubleshooting.

All diagnostic weights and evidence thresholds are **provisional until reviewed by a qualified motorcycle mechanic**. Source references support general checks, not the numerical weights or cross-model certainty. Recording that starting returned is a rider-reported outcome, not a certified diagnosis.

## Eight assignment features and demonstrations

| Feature | Demonstration |
| --- | --- |
| 1. Defined expert domain | Motorcycle starting/readiness faults; safety stops and relevant configuration branches. |
| 2. Adaptive consultation | Brand → version → year → fuel profile → symptom-specific follow-ups; EFI versus carburettor versus electric. |
| 3. Incomplete information | Unknown bike and unknown answers continue using observable evidence without inventing specifications. |
| 4. Alternative solutions | Rank multiple causes and provide a separate verification/check plan for each. |
| 5. Advisory certainty | Relative likelihood percentages among ranked causes (sum to 100%); provisional shares, not calibrated probabilities. |
| 6. Recommendations | Practical inspection/check guidance, safety escalation and recorded follow-up outcome. |
| 7. Heuristic knowledge | Clicking, light behaviour, storage, controls, fuel availability and post-washing timing provide provisional evidence. |
| 8. Explanations | Why this question, why each result, observed facts, fired rule IDs, priorities, agenda and source links. |

This maps the eight features stated in this conversation and the existing README. No separate assignment rubric or other ChatGPT project chats are available in this checkout.

## Verification and delivery

- Run `python -m unittest -v`, including catalogue, inference, HTTP and complete-flow regression tests.
- Start `python app.py` and verify unknown-bike, EFI, carburettor and kick-start flows in the browser. Also check year matching, ambiguous fuel systems, rain/washing and electric-drive isolation.
- Preserve review/edit, back navigation, retry, reset, on-page assessment details and tab-local resume behaviour.
- Check the configured GitHub remote before pushing. The agreed destination is `https://github.com/aroshwijesinghe/StartWise-expert-system`.
- Report browser/environment verification blockers honestly; do not describe an API test as a browser test.

## Research and provenance

Checked 2 December 2026:

- [Yamaha Sri Lanka FZ V2](https://yamaha.lk/fz-v2/): EFI and electric start for the local listed version; not historical year verification.
- [Yamaha Sri Lanka Ray ZR 115](https://yamaha.lk/ray-zr-115/): retain the separate local listing; do not silently equate its name with every 113 cc table entry.
- [Honda Sri Lanka Dio 125](https://honda.lk/honda-dio125): PGM-FI and self start for the local listing.
- [TVS Raider Sri Lanka](https://www.tvsmotor.com/en/lk/our-products/tvs-raider): EFI and electric start; [TVS Lanka listings](https://tvslanka.lk/ourproducts?category=motorcycle) corroborate Sport 110 EFI.
- [Honda starting checks](https://global.honda/en/motorcycle-aftersales/plusone/202406.html): general starting controls and observation guidance; consult the actual model’s manual.
- [Suzuki owner manual, washing precautions](https://www.suzukimotorcycles.com.au/wp-content/uploads/2021/06/99011-23KA3-01A_GSX-S125M1_GSX-R125M1.pdf#page=197): avoid directing water at vulnerable components. The diagnostic moisture rule is a provisional inference, not a universal repair instruction.
- [TVS iQube indicators](https://www.tvsmotor.com/-/media/Feature/Owners/UserManual2026/Electric/TVS-iQube-31-kWh.pdf#page=12): model-specific readiness/fault indications used as general EV triage reference, not proof that all listed electric bikes have identical equipment.
