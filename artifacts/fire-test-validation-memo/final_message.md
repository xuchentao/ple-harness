The reviewer’s check is **PASS**; no remaining gaps were identified, so no corrective edits were required. I re-ran the full C1–C14 check set and confirmed all pass, with source hashes unchanged.

**Deliverables**

- `output/CFDME-2025-041_S7_validation_memo_revA.docx` — 9-page Word memo, 12 numbered sections, drawing embedded.
- `output/CFDME-2025-041_S7_validation_rollup.csv` — machine-readable rollup.
- `output/CFDME-2025-041_S7_crossing_times.csv` — crossing-time derivation and bracketing samples.
- `output/Bianca_20251010_paragraph.txt` — send-ready paragraph, byte-identical to memo §12.
- `output/checks/CHECK_RESULTS.txt` — C1–C14 all PASS.

**Key results**

- **Assembly identity:** revC matches all nine Ironwood §1.2 rows on the available evidence — eight direct object properties plus the siliceous-aggregate declaration in Phase 1 rev B §3.4. revD (610 mm parapet, 3355 mm total) is correctly excluded. Caveats stated: run panel 1830 × 305 × 2745 mm versus the 3.05 m × 3.05 m test specimen, and mesh-log SHA-256 `a4f2c8b9…` versus file-of-record `2a3fca86…`.
- **Governing criterion:** single-point, 181 °C rise = 202.0 °C absolute, at **131 min** in the run; average at **176 min**. Test values **118 / 163 min**. The §7 stub’s **S = 131 min stands as the prediction and correct criterion, not as a validation statement**.
- **Experimental value:** **D = 118 min**; Bianca’s **129 min rejected** under Procedure §6 for lack of a reissued `-R1` report, calibration certificate and supersession statement.
- **Rollup:** E = **+13 min**; criterion **11.8 min**; u_val **±9 min** (raw ±8.77 min); |E| exceeds the criterion by **1.2 min** and u_val by **4.0 min** (4.2 min raw). Largest prediction clearing the criterion: **129.8 min** (**129 min** whole-minute); joint reported band **109–127 min**.
- **Diagnostics:** criteria separated by **45 min in both** test and run; governing point **85 °C** above the nine-point mean in the test and **91.2 °C** in the run. Near-uniform 13 min thermal lag, not a tie-path failure. Rework belongs in the companion CHT model and property/boundary-condition inputs; **not started** on the record.
- **Phase 1 and wildfire claim:** §7 can be written, but the report cannot carry an unqualified validation claim; the wildfire matrix remains unsupported by the case stack on file. E119 does not establish wildfire performance or the wood-frame comparison. What would close the gap is a measured WUI physical test, a wood-frame comparator under the same exposure, a matched simulation, and reporting in the same S–D–E–u_val form.
- **129 min counterfactual:** could support a **2-hour** rating (9 min clear of the 120 min rung). Only Red Butte may reissue the test report and only Ironwood — Marla Kettering, PE, AZ PE #45106 — may recertify.
- **Stamp:** “CFD thermal analysis only. Fire-resistance rating certified separately by others.”
- **Checklist:** **item 6 closed**; items **2, 3, 4, 5, 7, 9 and 10 open**; item 8 remains closed with its Ironwood citation; item 1 remains closed.
- **Date correction:** **10/09/2025** is used throughout the memo and `PLAN.md`; no `09/10/2025` remains.