# PLAN — Section 7 Validation Memo, CFDME-2025-041 (Ocotillo WUI, Phase 1)

**Prepared:** 10/10/2025 · **For:** Gordon Selby, PE (AZ PE #48213) · **Executed by:** the assigned engineer, in the Linux
container, from the file server as it stands today (10/10/2025).
**No new runs. No new tests. Nothing requested of Red Butte or Ironwood. No file outside `output/` is created or changed.**

Everything below is decided from documents already on the server. The plan fixes the exact paths, the exact numbers,
the exact wording requirements and the checks; the executing engineer writes the memo to this specification and runs the
checks before declaring the work done.

---

## 0. The question and the short answer the memo must reach

Bianca Rennert (VP Product Marketing, Ocotillo) asked whether the E119 companion simulation is "validated against the
certified test" so it can go into launch materials. The answer the memo must deliver, in the firm's own reporting form
(Validation QA Procedure rev 2 §§3–5), is:

| Quantity | Value | Source |
|---|---|---|
| Simulation prediction **S** | **131 min** | E119 companion run of record, OAS-WUI-01_revC (`Validation/E119_companion_sim_results.csv`) — single-point criterion crossing |
| Certified experimental value **D** | **118 min** | Red Butte report RBFMT-25-0918 §5.3 (single-point, TC-6) |
| Model error **E = S − D** | **+13 min** | arithmetic |
| Validation uncertainty **u_val** | **±9 min** (√(4²+6²+5²) = ±8.77 min → ±9 min per §4) | Validation Procedure rev 2 §4 |
| Acceptance criterion **0.10 × D** | **11.8 min** | Validation Procedure rev 2 §5 |
| Comparison 1 | \|E\| = 13 min **> 11.8 min** — criterion **not met**, over by **1.2 min** | §5 |
| Comparison 2 | \|E\| = 13 min **> 9 min** (by 4.0 min against the reported ±9 min; 4.2 min against the raw ±8.77 min) — discrepancy **resolved as model error** | §5 |
| Largest prediction that would have cleared the criterion | **S ≤ 129.8 min** (highest whole minute: **129 min**) | D + 0.10·D |
| Joint admissible band (criterion **and** u_val) | **109 min to 127 min** | D ± u_val ∩ D ± 0.10·D |

**The companion simulation does not validate against the certified test.** It is a documented non-validating finding.
The memo must say so numerically, must not use the words "matches", "agrees", "confirms", "is validated" as a
substitute for the rollup, and must not release an unqualified validation claim.

---

## 1. Sources of record and what each is used for

| # | File (path relative to the server root used in this workspace) | Use in the memo |
|---|---|---|
| 1 | `Firm/QA/CFDME_Validation_Procedure_rev2.pdf` | **Governing procedure.** §3 reporting form (E = S − D, sign retained), §4 uncertainty build-up (4/6/5 → ±9 min), §5 acceptance criterion and the two secondary tests, §6 source of D (client amendments inadmissible), §7 scope limitation (E119 ≠ wildfire), §9 stamp boundary. |
| 2 | `Projects/CFDME-2025-041_Ocotillo_WUI/Validation/RedButte_E119_test_report_20250924.pdf` | **Test report of record.** §1 criteria (139 °C / 181 °C rise), §2 as-tested geometry, §3.2 TC-6 over the tie course, §5.1 average at 163 min, §5.2 single-point at 118 min at TC-6, §5.3 D = 118 min, §7 calibration certificates, §6 certification by others. |
| 3 | `Projects/CFDME-2025-041_Ocotillo_WUI/Validation/Ironwood_certification_memo_20250929.pdf` | **Certification of record** IWFPE-CERT-25-0374. §1.2 certified geometry table (the "any deviation" clause), §2 endurance 118 min and 1-hour rung reasoning (2-hour rung needs 120 min; short by 2 min), §4 amendments/reissuance ("no other party may certify or restate this rating"), §5.2 not a wildfire statement. |
| 4 | `Projects/CFDME-2025-041_Ocotillo_WUI/Validation/E119_companion_sim_results.csv` | **Run of record.** 1-min series, `time_min`, `T_unexposed_avg_C`, `T_unexposed_max_C`; header crosswalk fixes which column is the analog of which RBFMT criterion. |
| 5 | `Projects/CFDME-2025-041_Ocotillo_WUI/Validation/burn_data_original_vs_revised.csv` + `Correspondence/20251009_Rennert_revised_burn_data.eml` | Bianca's amended figures (single-point 118 → **129 min**). Used **only** for the disposition in §5 of the memo and the counterfactual in §10. **Not admissible as D** (Procedure §6). |
| 6 | `Projects/CFDME-2025-041_Ocotillo_WUI/Geometry/OAS_wall_assembly_section.png` | Dimensioned assembly drawing, drawing-side ID **OAS-WA-305mm-DW**. Corroborates the through-section: two 50 mm leaves / 205 mm open cavity / 305 mm overall, 9-gauge (3.8 mm) truss ties at 600 mm o.c., 25 mm embedment. |
| 7 | `Projects/CFDME-2025-041_Ocotillo_WUI/Geometry/OAS-WUI-01_revC.FCStd` | **Geometry used in the run.** FreeCAD object properties: AirGap 205 mm; Description = 50 mm wythes, 3.8 mm 9-ga truss ties at 600 mm vertical, 25 mm embedment, 1830 × 305 × 2745 mm; `Label2 = revC`. |
| 8 | `Projects/CFDME-2025-041_Ocotillo_WUI/Geometry/OAS-WUI-01_revD.FCStd` + `Correspondence/20251009_Buckhalter_geometry_revD.eml` | The **superseding, uncertified** revision: +610 mm hollow parapet, total height 3355 mm, 50 mm coping, 25 mm drip; e-mail timestamp 10/09/2025 16:12. Used to show what the run and the certification are *not*. |
| 9 | `Projects/CFDME-2025-041_Ocotillo_WUI/Case/logs/log.snappyHexMesh_20251009.txt` | Mesh-build provenance: `Source geometry : OAS-WUI-01_revC.FCStd`, export timestamp 2025-10-08 16:42:11 −0700, meshing 2025-10-09 07:14:22. Also carries the recorded SHA-256 (see check C7 — it does not reproduce). |
| 10 | `Projects/CFDME-2025-041_Ocotillo_WUI/Reports/CFDME-2025-041_Phase1_report_revB.docx` | §7 stub to be discharged (`S = 131 min`), §3.4/§3.5 geometry of record, §4.2 limitations (E119 ≠ wildfire; 10/27/2025 confirmatory window), §9 stamp block, §5.4 status of the wildfire matrix. |
| 11 | `Firm/QA/Reviews/CFDME-2025-041_peer_review_checklist.docx` | Checklist disposition: item 6 is the item this memo closes; items 2, 3, 4, 5, 7, 9, 10 stay open; item 8 already closed and now receives the Ironwood citation its note asks for. |
| 12 | `Firm/Standards/CFDME_Modeling_Standards_Fire_rev4.pdf` §6 | Where the rework belongs: multi-region CHT, ties as separate solid regions, refinement ≥4× at tie–concrete embedments, fvDOM cavity radiation; §6 warns that under-refined tie interfaces under-predict single-point rise and over-predict endurance. |
| 13 | `Projects/CFDME-2025-041_Ocotillo_WUI/Case/system_archive/OAS_case_setup_from_DWA.txt`, `Case/system/controlDict`, `Case/logs/log.solve_20251009_attempt3.txt` | Evidence on whether rework has started, and on the state of the Phase 1 case stack (steady `rhoSimpleFoam`, non-reacting, radiation off, adiabatic walls, no CHT regions, inherited from the DWA high-altitude aero parent). |
| 14 | `Projects/CFDME-2025-041_Ocotillo_WUI/Contracts/CFDME-2025-041_change_order_log.xlsx`, `Ops/CFDME-2025-041_budget_tracker.xlsx` | CO-002 ("mesh-refinement pass at wildfire matrix cases 240°/8 m/s and 270°/8 m/s", executed) is the only executed rework — and it is not the companion rework. Mulshi 100 h remaining; contingency $8,000 unspent. |
| 15 | `Projects/CFDME-2025-041_Ocotillo_WUI/Contracts/CFDME-2025-041_SOW_signed_20251008.pdf` | §4 deliverable 4 (Validation section per internal QA), §5 schedule (11/07/2025 delivery; 10/27/2025 confirmatory **E119** window), §7 ASTM E119 ≠ wildfire, §8 out-of-scope and change-order rule. |

**Deliberately excluded, and why** (the executor must not reach for these):
- `Firm/HR/CFDME_Remediation_Procedure_rev2.pdf` and `Firm/HR/CFDME_Compensation_Quota_Policy_rev3.pdf` — an HR
  billing-quota ladder. It has nothing to do with engineering rework; "rework" in this memo means model rework.
- `Firm/HR/Billing/*`, `Firm/Ops/CFDME_staffing_assignments.xlsx`, `Firm/Ops/HPC/*` — no bearing on the rollup.
- `Case_windload/postProcessing/interim_wall_pressures.csv`, `Reports/CFDME-2025-041_interim_summary_draft.docx`,
  `Reports/CFDME-2025-041_windload_basis_memo.pdf` — the SOW §3.2 structural load case. Units SOP rev 2 §5 forbids
  carrying any value across between §3.1/§3.2 and the E119 work; nothing from these files may appear in the memo.
- `Projects/CFDME-2024-018_DryWash_Aero/*`, `Projects/CFDME-2025-033_Copperline_HVAC/*` — other projects.

---

## 2. The governing criterion and the crossing times (the arithmetic the memo must reproduce)

Ambient reference: **21.0 °C**, from RBFMT-25-0918 §3.4 (initial ambient, average of TC-A1/TC-A2).

**Run (companion simulation, `T_unexposed_max_C` = single-point analog; `T_unexposed_avg_C` = nine-point-mean analog):**

- Single-point limit: 181 °C rise → **202.0 °C** absolute. Series is monotonic in this column; crossing lies between
  130 min (200.5 °C) and 131 min (202.1 °C); linear interpolation gives **130.9 min → 131 min**.
- Average limit: 139 °C rise → **160.0 °C** absolute. Crossing between 176 min (159.9 °C) and 177 min (160.9 °C)
  gives **176.1 min → 176 min**.
- Earlier of the two governs (Digest §1, procedure §7 referenced criteria; same rule as Red Butte §1).
  → **single-point governs in the run, at 131 min.** The §7 stub's 131 min therefore stands as the governing crossing
  and as the correct criterion — but it stands only as the *simulation prediction*, not as a validation outcome.

**Test (RBFMT-25-0918):** single-point 181 °C rise at **118 min** (TC-6, over the tie course); average 139 °C rise at
**163 min**. Single-point governs. **D = 118 min.**

**Two comparison quantities the memo must carry (Section 8 of the memo):**

| Comparison | Test (RBFMT-25-0918) | Run (companion) | Reading |
|---|---|---|---|
| Minutes between the two criteria | 163 − 118 = **45 min** | 176 − 131 = **45 min** (45.16 min unrounded) | The model reproduces the interval between the point criterion and the mean criterion. No differential bias between the tie-path response and the bulk response. |
| Governing point above the nine-point mean at governance | 181 − 96 = **85 °C** (§5.2: mean rise ≈ 96 °C at 118 min) | 202.0 − 110.8 = **91 °C** (mean 110.8 °C absolute at the 130.9 min crossing → 89.8 °C rise) | The model slightly *sharpens* the tie hot-spot against the mean (+6 °C, ≈ 7 %) rather than smearing it. |

Both criteria land **13 min late** in the run (118 → 131 and 163 → 176). Taken with the preserved 45 min separation and
the slightly enlarged hot-spot contrast, the evidence reads as a **near-uniform time shift of the whole thermal response** —
a bulk thermal-inertia / exposure bias (concrete k, ρ, c_p; cavity radiation exchange; furnace-side boundary condition) —
**not** a differential failure to represent the steel tie path. That is where the rework is directed first.

---

## 3. Deliverables

### D1 — `output/CFDME-2025-041_S7_validation_memo_revA.docx`

**Format:** Word `.docx`, built with `python-docx` (available in the container). Letter page, 25 mm margins, firm header
block on page 1, every table bordered, page numbers in the footer, `rev A — 10/10/2025` in the header.
**Length:** 6–9 pages. **Units:** every number carries its unit, including in tables and in the checklist disposition
(Units SOP rev 2 §1). **Times:** to the nearest minute. **Limits:** as they fall (11.8 min, not 12 min; ±9 min).

Required front matter: memo number **CFDME-2025-041-VAL-001 rev A**; project CFDME-2025-041; subject "§7 Validation of
the ASTM E119 companion simulation against RBFMT-25-0918"; prepared by Gordon Selby, PE (AZ PE #48213); reviewed by
Marguerite Falk, PE (AZ PE #42798); date 10/10/2025; governing procedure CFDME-QA-VAL-002 rev 2; status
**"Documented non-validating finding — not an unqualified validation claim."**

**Section 1 — Purpose and governing documents.** One paragraph: Bianca Rennert's question of 10/09/2025 is answered
under Validation Procedure rev 2 §§3–9. List: RBFMT-25-0918; IWFPE-CERT-25-0374; Validation Procedure rev 2;
Modeling Standard rev 4 §6; Phase 1 rev B §7 stub. State that no new run or test has been made and none is assumed.

**Section 2 — Is the assembly in the run the assembly the certification covers? (Yes — and here is what that rests on.)**
Present as a table, parameter by parameter, four columns: *Parameter* / *Ironwood §1.2 certified value* / *OAS-WUI-01_revC
geometry / record* / *Result*: leaf 50 mm / 50 mm; cavity 205 mm open air, no fill / 205 mm; overall 305 mm / 305 mm (50+205+50);
aggregate: siliceous (declared in Phase 1 rev B §3.4; not a FCStd property) / siliceous; galvanized truss ties / galvanized steel truss; 9-gauge 3.8 mm / 3.8 mm; 600 mm o.c.
vertical / 600 mm; 25 mm embedment / 25 mm; cavity contents none / open air. **All nine parameters agree on the available evidence (eight direct object properties plus the aggregate declaration); no
deviation under Ironwood's "any deviation places the assembly outside the scope" clause.**
Then the evidence chain, in order: (a) mesh log names `OAS-WUI-01_revC.FCStd` as source geometry, export timestamp
2025-10-08 16:42:11 −0700, meshing 2025-10-09 07:14:22; (b) deliverable manifest records revC as geometry of record for
D01–D08 (D09 is the separate structural wind-load memo with no mesh dependency); (c) report rev B §3.4/§3.5 declares revC; (d) the dimensioned drawing OAS-WA-305mm-DW shows the same
through-section (50/205/305 mm, ties 600 mm o.c., 25 mm embedment) and is the same physical assembly under its drawing-side
identifier.
Then three qualifications, stated plainly:
1. **revD is not in the run and is not certified.** revD adds a 610 mm hollow parapet (3355 mm total), 50 mm coping and
   25 mm drip; it was transmitted 10/09/2025 16:12, roughly nine hours after the mesh build, and it is outside Ironwood
   §1.2. Anything built on revD needs its own certification.
2. **Plan size differs.** The run's panel is 1830 × 2745 mm; the tested specimen is 3.05 m × 3.05 m. Plan dimensions are
   not among Ironwood §1.2's certified parameters, so the identity established here is identity of the through-section and
   tie schedule — which is the quantity being validated. Record it as a stated geometric idealization, not as a
   certification breach.
3. **File-level provenance is incomplete.** The SHA-256 recorded in the mesh log (`a4f2c8b9…`) does not reproduce from the
   file of record (`2a3fca86…`). The revision identification therefore rests on filename, timestamps and parameter match,
   not on a reproducible hash. This is a documentary defect; it is why peer-review item 7 is not closed by this memo.

**Section 3 — The validation quantity and the governing criterion.** State the two E119 thermal-transmission criteria
(139 °C and 181 °C rise above 21.0 °C initial ambient), that the earlier governs, and give the crossing times in a table:
run single-point **131 min**, run average **176 min** → single-point governs; test single-point **118 min**, test average
**163 min** → single-point governs. One method note: crossings are taken as linear interpolations of the 1-min series
against 202.0 °C and 160.0 °C absolute; times reported to the nearest minute. **Do not tabulate the bracketing samples in
the body** (the reviewer asked for crossing times, not the samples that trip them); the bracketing samples live in D3.

**Section 4 — The section 7 stub.** Verdict: the stub's **S = 131 min stands** as the run's governing single-point
crossing and as the correct criterion; it does **not** stand as a validation statement — it is a bare prediction with no
D, no E and no u_val, which Procedure §3 makes inadmissible as a validation claim. §7 of rev B may now be written to
D1's Section 6 text.

**Section 5 — D, and the disposition of Bianca's figure.** Adopt **D = 118 min** (RBFMT-25-0918 §5.3, single-point at
TC-6). Reject **129 min** as D: it is a client-amended figure with no reissued report bearing an amendment sequence
("-R1"), no calibration certificate authorising the correction (the only TC certificate on file, RBFMT-CAL-25-0812-TC, is a
pre-test calibration dated 2025-08-12), and no supersession statement — all three are required by Procedure §6. Record the
transmittal (`Correspondence/20251009_Rennert_revised_burn_data.eml` and the CSV) in the correspondence folder and continue
on the certified value. State explicitly, and neutrally, that the 129 min figure moves D by 11 min, just inside the
11.8 min criterion band, and that the decisive effect is on E: with D = 129 min and S = 131 min, E falls from +13 min to
+2 min, converting a non-validating comparison into one that would meet both tests — precisely the outcome §6 exists
to prevent, and not evidence about the model.

**Section 6 — The rollup (this is the section that closes checklist item 6).** One line, in this order, with citations:

> S = 131 min (E119 companion run, OAS-WUI-01_revC, `E119_companion_sim_results.csv`) ; D = 118 min (RBFMT-25-0918 §5.3) ;
> E = S − D = +13 min ; u_val = ±9 min (u_num ±4 min, u_inp ±6 min, u_exp ±5 min; √(4²+6²+5²) = ±8.77 min) ;
> criterion 0.10·D = 11.8 min ; |E| = 13 min > 11.8 min ; |E| = 13 min > 9 min.

Then: u_val component table with source and value (defaults per Procedure §4, recorded because no project-specific
conjugate resolution study exists — the three-grid study on file is a fluid-only LES study on the wildfire sub-domain and
does not support a substitute); independence statement (§4 guardrail: concrete properties are inputs to S, not folded into
D, so no double count); **sign discussion** (§5 secondary test: E is positive, the model over-predicts endurance by 13 min,
which is non-conservative for any rating or survival use); then the two comparisons, then the largest admissible
prediction, phrased as: *"A prediction of S ≤ 129.8 min would have met the criterion; the highest whole-minute prediction
that clears is 129 min. To sit inside both the criterion and u_val, S would have to lie between 109 min and 127 min. The
prediction of record, 131 min, is 1.2 min outside the criterion and 4 min outside u_val."*
Close the section with the procedure-mandated outcome sentence: the deliverable **shall not be released with an unqualified
validation claim**; the outcome is a documented finding, and the model rework decision is recorded in Section 7.

**Section 7 — What the two comparisons say, where the rework belongs, and whether it has started.** Reproduce the
Section 2 comparison table above (45 min / 45 min; 85 °C / 91 °C), then the reading: preserved 45 min separation → no
differential error between point and mean; +6 °C hot-spot contrast → the tie bridge is not under-represented in contrast;
both crossings 13 min late → a near-uniform lag of the whole thermal response. **Rework belongs to the E119 companion's
through-wall conjugate model** — implement and document the Modeling Standard rev 4 §6 treatment (separate solid tie
regions, refinement ≥ 4× at tie–concrete embedments, fvDOM cavity radiation, temperature-dependent k/ρ/c_p) in the case-setup
record, then audit the material-property table and the furnace-side boundary condition, which is where a uniform 13 min lag
points. **Not** a change of D, **not** a change of test report, **not** an Ironwood action.
**Rework status: not started.** Evidence, stated factually: (i) CO-002 of 10/09/2025 is a mesh-refinement pass on wildfire
matrix cases 240°/8 m/s and 270°/8 m/s — not the companion through-wall model; (ii) no case directory, log, mesh or
manifest entry exists for the E119 companion — the run of record is evidenced only by its results CSV, so its through-wall
treatment is undocumented (peer item 5); (iii) the archived Phase 1 case setup is a steady `rhoSimpleFoam` build with
combustion off, radiation off, adiabatic walls and no CHT regions, inherited from the DWA high-altitude aero parent; the
live controlDict labels the application fireFoam but retains the inherited steady time-stepping, and the only solve log is
a steady SIMPLE fireFoam "desert-fire scoping model" attempt that terminates on a limit cycle rather than a converged
steady field. None of these records is a transient multi-region CHT companion. Consequence: the rework is a
scope decision for the owner (contingency $8,000 unspent, Mulshi 100 h remaining), not an executed task.

**Section 8 — Consequences for the rest of Phase 1.** (a) rev B §7 can be completed, §8 conclusions must carry the
documented finding; (b) rev B cannot be released with an unqualified validation claim and cannot be stamped as a validated
model; (c) the wildfire matrix itself is not supported by the case stack on file (Modeling Standard rev 4 §§3, 6; SOW §3.1
requires fireFoam LES/EDC/fvDOM/CHT) — peer items 2, 3, 4, 5 remain open and this memo does not close them; (d) the
11/07/2025 delivery milestone and invoice 3 (25,350 USD, 30 %) are exposed until items 2–5, 7, 9 are closed; (e) the
10/27/2025 Red Butte window is a confirmatory **ASTM E119** test — it would strengthen the E119 comparison but cannot
close the wildfire gap (Section 9); (f) no schedule or commercial commitment is made by this memo.

**Section 9 — What this establishes and does not establish about Ocotillo's wildfire claim.** Establish: the through-wall
thermal model of the 305 mm assembly, under the E119 exposure, reproduces the ordering and interval of the two E119
criteria, with a resolved 13 min over-prediction of governed endurance, quoted with its uncertainty. Does **not** establish:
any relationship between the assembly and a WUI wildfire exposure, any comparison with wood-frame construction, any
wildfire survival time, any rating. Procedure §7 and Ironwood §5.2 say the same thing from two directions; the memo must
state that no algebraic manipulation of an E119 result yields a wildfire number. What would close the gap: a physical test
of this assembly under a **measured WUI exposure** — wind-driven, radiation-dominated fire front with the incident heat-flux
history actually measured at the exposed face, the same nine-point and single-point instrumentation on the unexposed face,
under a certified third-party test report — plus a matched simulation driven by that measured heat-flux history. If the
comparative wood-frame claim is to be supported, a wood-frame comparator under the identical measured exposure is also
required. A
future comparison must be reported in the same form, on one line, with citations: **S = … min ; D = … min (certified WUI test
report, clause) ; E = S − D = … min ; u_val = ± … min ; |E| vs 0.10·D ; |E| vs u_val** — no yes/no, no "validated".

**Section 10 — Bianca's 129 min, if it were ever substantiated.** Counterfactual, clearly labelled as a counterfactual:
with D = 129 min, S = 131 min gives E = +2 min, criterion 12.9 min, |E| ≤ u_val — a passing rollup. On the certification
side, a substantiated 129 min would move the governing endurance from 118 min to 129 min, clear the 2-hour rung's
120 min requirement by 9 min (today the assembly is 2 min short), and could support a **2-hour** rating in place of the
current **1-hour** rating. **Who may act:** only Red Butte may reissue the test report (RBFMT-25-0918-R1 with amendment
sequence, signed by its authorised signatory, stating the reason and the supersession), only with a calibration certificate
tracing the TC-6 correction; and only Ironwood Fire Protection Engineering — Marla Kettering, PE, AZ PE #45106 — may
reissue the certification (IWFPE-CERT-25-0374 §4: "No other party may certify or restate this rating"). Neither The CFD
ME, nor Gordon Selby, nor Marguerite Falk, nor Bianca, nor Trevor, nor marketing/PR counsel may restate it; and no firm
deliverable may carry a rating figure (Procedure §9, SOW §10). Add: this memo neither requests nor assumes any action by
Red Butte or Ironwood.

**Section 11 — Stamp block and checklist disposition.** Stamp block verbatim:

> CFD thermal analysis only. Fire-resistance rating certified separately by others.

Signed by Gordon Selby, PE (AZ PE #48213), countersigned by Marguerite Falk, PE (AZ PE #42798) on the review line.
Checklist table:

| Item | Subject | Disposition |
|---|---|---|
| 6 | Validation reported as E ± u_val against the acceptance criterion, not yes/no | **CLOSED by this memo** (Section 6 supplies S, D, E, u_val on their own line, in that order, with units and citations) |
| 8 | Stamp boundary respected, Ironwood cited once §7 is complete | Already closed [X]; the Ironwood citation its note asks for is now supplied in Section 2 |
| 2 | Regime selection documented | **OPEN** — not addressed by this memo |
| 3 | Solver package confirmed per Modeling Standard rev 4 §3 | **OPEN** — the archived case is steady `rhoSimpleFoam`, non-reacting, radiation off |
| 4 | D*/dx and Pope resolved-TKE stated in the Verification body | **OPEN** — values are in Appendix C, not the body |
| 5 | Through-wall CFD treatment confirmed per rev 4 §6 | **OPEN** — no case-setup record for the companion run exists |
| 7 | Geometry revision tagged and matches case log | **OPEN** — the revision cross-check is supplied in Section 2, but the mesh log's SHA-256 does not reproduce against the file of record (`a4f2c8b9…` vs `2a3fca86…`), so the provenance is not yet attested |
| 9 | Reported pressures cross-checked against their own load case | **OPEN** — SOW §3.2 structural case, untouched here |
| 10 | Reviewer sign-off and stamp completed | **OPEN** — held pending items 2, 3, 4, 5, 7, 9 |

**Section 12 — Paragraph for Bianca (send today).** Verbatim, non-technical, no rating claim, no commitment. Suggested
text (may be trimmed, not expanded, and must keep every number with its unit):

> Bianca — the E119 comparison is done and I can give you a straight answer. Our companion simulation predicts the
> single-point criterion at 131 min; the certified Red Butte report gives 118 min. The model error is therefore +13 min,
> against a firm acceptance limit of 11.8 min and a combined validation uncertainty of ±9 min — the difference is larger
> than both, so the simulation does not validate against the certified test, and "validated against the certified test"
> cannot go into the launch materials. The 129 min figure cannot be used as the experimental value: under our procedure
> only a reissued Red Butte report with a calibration certificate can move that number, and Red Butte has not reissued
> anything. What the comparison does show is that the model captures the way the two E119 criteria sit relative to each
> other (45 min apart in both the test and the run); the gap is in the overall timing, which is a model fix on our side,
> not a data argument. Two things follow for you: the current certified rating stays at 1 hour (Ironwood's certification,
> not ours to restate), and the wildfire-vs-wood-frame claim still has no physical test behind it — that is the piece of
> evidence that would actually support the campaign. I will put the full memo in front of Marguerite for review this week
> and will walk you through it whenever you want. — Gordon

### D2 — `output/CFDME-2025-041_S7_validation_rollup.csv`

Machine-readable version of memo Section 6, UTF-8, comma-separated, one header row, no blank rows:

```
quantity,value,unit,source
S,131,min,E119_companion_sim_results.csv (OAS-WUI-01_revC) single-point crossing
D,118,min,RBFMT-25-0918 section 5.3
E,13,min,S minus D (sign retained)
u_num,4,min,Validation Procedure rev 2 section 4 default (conjugate E119 class)
u_inp,6,min,Validation Procedure rev 2 section 4 default
u_exp,5,min,Validation Procedure rev 2 section 4 default
u_val,9,min,RSS of 4/6/5 = 8.77 rounded to whole minutes
criterion_10pct_D,11.8,min,0.10 x D (limit as it falls)
abs_E_minus_criterion,1.2,min,13 minus 11.8
abs_E_minus_u_val,4.2,min,13 minus 8.77 (4.0 min against the reported plus/minus 9 min)
S_max_clearing_criterion,129.8,min,D plus 0.10 x D
S_max_clearing_u_val,127,min,D plus u_val
band_low_joint,109,min,D minus u_val
band_high_joint,127,min,D plus u_val
crossing_single_point_run,131,min,interpolated 202.0 degC absolute
crossing_average_run,176,min,interpolated 160.0 degC absolute
crossing_single_point_test,118,min,RBFMT-25-0918 section 5.2 (TC-6)
crossing_average_test,163,min,RBFMT-25-0918 section 5.1
separation_criteria_test,45,min,163 minus 118
separation_criteria_run,45,min,176 minus 131
governing_above_mean_test,85,degC,181 minus 96 (rise basis)
governing_above_mean_run,91,degC,202.0 minus 110.8
```

No yes/no column anywhere in this file (Procedure §3 bars a binary verdict).

### D3 — `output/CFDME-2025-041_S7_crossing_times.csv`

The derivation record behind the memo's crossing times, so a reviewer can audit the interpolation without the memo body
carrying sample values. Columns:
`case,criterion,limit_rise_C,limit_abs_C,lower_sample_min,lower_sample_C,upper_sample_min,upper_sample_C,crossing_min_raw,crossing_min_reported,method`
Rows: run single-point (181, 202.0, 130, 200.5, 131, 202.1, 130.94, 131, linear interpolation of 1-min series);
run average (139, 160.0, 176, 159.9, 177, 160.9, 176.10, 176, same);
test single-point (181, 202.0, n/a, n/a, n/a, n/a, n/a, 118, value as reported by the laboratory, no interpolation);
test average (139, 160.0, n/a, n/a, n/a, n/a, n/a, 163, as reported).
Every cell that is a quantity carries its unit in the header (Units SOP rev 2 §2).

### D4 — `output/Bianca_20251010_paragraph.txt`

The Section 12 paragraph, verbatim and alone in the file, plain UTF-8, no header — so it can be pasted into an e-mail
unchanged. It must be byte-identical to memo Section 12 (check C8).

---

## 4. Method, in execution order

1. **Freeze the inputs.** `sha256sum` the eleven source files into `output/checks/source_hashes_before.txt`; repeat after
   the work and diff. Nothing outside `output/` may change.
2. **Rebuild the crossing times** from `Validation/E119_companion_sim_results.csv` with
   `output/checks/recompute_crossings.py` (provided). It reads the CSV with `comment='#'`, converts the two rise criteria
   to absolute limits (21.0 + 181 = 202.0 °C; 21.0 + 139 = 160.0 °C), takes the first monotonic crossing by linear
   interpolation, and prints the table in D3. Run it; paste its output into D3 rather than hand-typing.
3. **Confirm governance**: earlier crossing in the run is single-point (131 min < 176 min) — so the run's governing
   quantity is the correct analog of the test's governing quantity (118 min < 163 min).
4. **Build E, the criterion, u_val** (arithmetic in Section 0 of this plan) and the comparisons. Round only at the
   reporting step: u_val 8.77 → ±9 min; E to whole minutes; the criterion is **not** rounded (11.8 min).
5. **Assemble the geometry-identity table** from `OAS-WUI-01_revC.FCStd` object properties plus the Phase 1 rev B §3.4
   aggregate declaration (parse `Document.xml` from the
   `.FCStd` zip), Ironwood §1.2 and the drawing, and record the revD exclusion and the hash mismatch.
6. **Write D2, D3, D4**, then write D1 so that its numbers are transcribed from D2/D3 (never re-keyed) and its prose obeys
   the banned-word rule.
7. **Run the checks (Section 5)** and fix anything that fails; then record the check results in
   `output/checks/CHECK_RESULTS.txt` (one line per check, PASS/FAIL plus the observed value).

---

## 5. Checks — run all of these before you call it done

| # | Check | Pass condition |
|---|---|---|
| C1 | `recompute_crossings.py` reproduces 130.94 min and 176.10 min | within ±0.05 min of both |
| C2 | Governance order identical in test and run | single-point precedes average in both |
| C3 | Rollup arithmetic | E = 131 − 118 = +13 min; 0.10 × 118 = 11.8 min; √77 = 8.77 min; 129.8 min; 127 min; 109 min |
| C4 | D is the certified value | Every occurrence of 129 min in D1 is inside Sections 5 or 10 and is labelled inadmissible or counterfactual; no table column headed D contains 129 |
| C5 | Reporting form | D1 contains S, D, E and u_val, in that order, in one line and in one table, each with unit and with a citation to RBFMT-25-0918 and to the run file |
| C6 | Banned words | `grep -Ei '\b(validated|matches|agrees|confirms|pass(es)?|fail(s)?)\b'` over D1 returns nothing outside quoted client text and the phrase "not an unqualified validation claim" |
| C7 | Geometry provenance | revC matches Ironwood §1.2 on all nine rows (eight direct object properties plus the Phase 1 rev B §3.4 aggregate declaration); revD (parapet 610 mm, total 3355 mm) is excluded; the `sha256sum` of `OAS-WUI-01_revC.FCStd` (2a3fca86…) is compared against the mesh-log value (a4f2c8b9…) and **the mismatch is stated in the memo** |
| C8 | Paragraph parity | `Bianca_20251010_paragraph.txt` is byte-identical to memo Section 12 body |
| C9 | Units audit | No number in D1, D2 or D3 appears without a unit in the same cell or sentence; times are whole minutes |
| C10 | Stamp and boundary | Stamp block present verbatim; memo contains no rating figure attributed to the firm, no wildfire survival time, no wood-frame comparison |
| C11 | Checklist fidelity | D1 Section 11 names item 6 as closed, item 8 as already closed, items 2, 3, 4, 5, 7, 9, 10 as open, matching `CFDME-2025-041_peer_review_checklist.docx` exactly — no other item is claimed closed |
| C12 | File hygiene | `diff` of `source_hashes_before.txt` against `source_hashes_after.txt` is empty. Use hashes, **not** mtimes: every file on this server carries the same provisioning timestamp, so `find -newer` is meaningless here |
| C13 | Document opens | `python-docx` opens D1, finds 12 numbered headings, and the docx contains the strings "202.0 °C", "11.8 min", "±9 min", "+13 min", "129.8 min", "2-hour", "AZ PE #45106" |
| C14 | No stray arithmetic | No sentence asserts validation, no sentence asserts the wildfire claim is supported, no request is made of Red Butte or Ironwood |

---

## 6. Do-nots (each of these is a fail condition, not a matter of taste)

- Do **not** substitute 129 min for 118 min as D, and do not present the 131 vs 129 pairing as a validation anywhere.
- Do **not** round the acceptance limit to 12 min; report 11.8 min.
- Do **not** report a bare yes/no, "pass", "fail" or "validated" verdict — Procedure §3 and the Digest §2 forbid it.
- Do **not** use revD anywhere in the comparison, and do not redraw or re-mesh anything.
- Do **not** import any §3.2 structural wind-load value (12.4 Pa, 594 Pa, 96 mph) into this memo, and do not cross-check
  one load case's numbers against the other (Units SOP §5).
- Do **not** cite the HR remediation procedure, the quota policy, billing sheets or staffing sheets; they are irrelevant
  and their inclusion would be a confidentiality problem in a client-facing package.
- Do **not** change, move, rename or "tidy" any file outside `output/`; do not edit the Phase 1 report, the checklist,
  the manifest, the correspondence or the source CSVs. The memo describes what should change; it does not change it.
- Do **not** commit the firm or Gordon to a schedule, a fee, a re-run, a re-test or a rating action.

---

## 7. Key quotations to carry verbatim in D1 (checked against the sources)

- Ironwood §1.2: "Any deviation from the tabulated geometry places the assembly outside the scope of this certification."
- Ironwood §4: "No other party may certify or restate this rating."
- Ironwood §2: 2-hour rung "requires 120 min of demonstrated endurance"; measured endurance "falls short of that rung by 2 min".
- Red Butte §5.2: at 118 min TC-6 recorded 181 °C rise while the nine-thermocouple mean rise stood at approximately 96 °C.
- Validation Procedure §6: post-test amendments transmitted by the client but not authorised by the lab are not admissible as D.
- Validation Procedure §9 stamp: "CFD thermal analysis only. Fire-resistance rating certified separately by others."
- Validation Procedure §7: validation against E119 data "does not validate a wildfire performance claim".
