The second review also returned **PASS** with no defects to fix — the only packaging nit was that the reviewer's byte-for-byte restore had left the loose files timestamped at/after the archive, so I re-made `submission.zip` from the unchanged deliverables. All six members hash identical to the loose files, and the zip is now newer than every one of them.

## Final state

`/filesystem/field_eng__constructability_4d__blind/output/submission.zip` — six files, 125 670 bytes uncompressed, validated from inside the archive:

| File | Size | Content / key results |
|---|---|---|
| `construction_sequence.csv` | 24 634 B | 294 rows — every issued activity once, ids verbatim, issued durations and crane hours, `finish = start + duration` from day 0, all 308 issued edges (identical to `precedence_index.csv`) declared and honoured plus the clause‑7.2 cross-level edge, early-strike ages with reshoring (7 d M40‑PUMP / 4 d M50‑HE), workspace volumes on the issued geometry. **Peaks: 9.77/10 crane‑h, 6/8 gangs, 3581 sf (3583 strike-inclusive) of 3600 yard soffit, 106.8/120 ft face, 15/16 laydown, 1/1 stair core; completion day 199 of 250.** |
| `stability_check.csv` | 2 424 B | 42 zone-lifts keyed on level+zone, `temporary_bracing`, `pass`; demand = max(12·exposed sf, 2 %·q·A), capacity = 4000 lb × braced bays ≥ demand. |
| `occupancy_report.csv` | 1 796 B | 42 rows recomputed from the declared sequence itself (occupied, shored, crane-hour totals, laydown units) — exact. |
| `temporary_works.json` | 73 939 B | 42 lifts × 5 sections, all required fields; SP‑16 (q·s² ≤ 5962 ≤ 6000, 13.83 ft extension), RS‑16 at 8 ft installed at strike / removed at pour+28, SF‑3/SF‑5 with 750/1000/1750 lb duty exact, 3000/4500/7500 lb platforms, 42 in guardrails, ties at 13.0/32.5 and 19.5/45.5 ft, bearing ≤ 1838 psf, crane at the nearest stand (78.5–82.3 ft) within chart capacity, Option (3), 10 ft Table A, demarcation 145 ft. |
| `constraint_register.csv` | 15 563 B | 97 rows — all 31 `TWP-09_parameters.csv` values verbatim, every TWP‑09 clause 1.1–10.3, and only in-force CFR paragraphs (.451/.703/.250/.34/.1408); no superseded, baseline or MS‑14 citation. |
| `method_note.md` | 7 314 B | 1 284 words — rev C over rev B (rejected values named), issued list over the rev‑A baseline, schedules over the partial IFCs, MS‑14 out of scope; strike/reshore method; governing constraint per zone; margins; LivingBIM DOI 10.5281/zenodo.17934615, CC BY 4.0. |

My independent re-simulation (both the clause‑3.2 half-open and the strike-day-inclusive day conventions) and the full temporary-works re-derivation both report **zero failures**.