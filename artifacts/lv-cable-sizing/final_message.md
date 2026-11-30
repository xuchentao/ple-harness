The package is rebuilt at `/filesystem/electrical__lv_cable_sizing__blind/output/submission.zip` — all checks pass, `unzip -t` clean.

## Fixed as instructed (8 of 9)

1. **`front_sheet` `max_cumulative_branch_vd_pct`** now computed from the schedule → **4.928**, with a companion row naming B‑17, plus `max_cumulative_feeder_vd_pct` 2.777 and `largest_service_phase_ampacity_a` 2088.66 generated the same way (no more hard-coded values anywhere on the front sheet).
2. **CR‑024** now reads "Worst cumulative at the load is 4.93 percent (B‑17: SE‑1 1.043 + F‑05 1.538 + B‑17 2.347 = 4.928)".
4. **§3 service rationale rewritten.** The 1.114 % comparison is gone; it now states that six sets are forced by the 2000 A bus: 600 kcmil Cu in DB‑1 gives at most 376.9 A/set at +30.3 K mutual heating, so five sets reach only 1884 A, while six 500 kcmil sets carry 2089 A.
5. **§5 watts per metre now shows the arithmetic:** W_j = 3 × (1732/6)² × Rac(90) = 3 × 288.7² × 9.563 × 10⁻⁵ Ω/m = **23.9 W per metre**. (9.563 × 10⁻⁵ Ω/m is the Cascadia 500 kcmil Rac 0.0278 Ω/kft referred to 90 °C; the 1.153 × 10⁻⁴ Ω/m implied by 28.8 W/m does not correspond to any 500 kcmil Cu resistance in the data of record.)
6. **CR‑117** worked example corrected: "B‑08 #10 raised to **#6** (phase #8 against an ampacity minimum of #12)". F‑05 #3 → 250 kcmil retained.
7. **SE‑1 row** now states both rules: "sized to the ampacity of the MSB‑1 main bus, 2000 A, and not to the 1600 A main overcurrent device (UFC 3‑501‑01 3‑2.3.3; EDS‑26 2.2): six sets × 348.11 A = 2089 A … voltage‑drop load DECLARED at the 1600 A main‑device rating per EDS‑26 2.3".
8. **Five rows added** (register now 156): UFC 3‑501‑01 3‑2.7.4.4.1 (End‑of‑Line), 3‑2.7.4.4.2 (full feeder length), 26 05 19 1.5 (submittals), 26 24 16 2.2 (terminals listed for the material and size shown), 26 05 33 2.4 (EPC‑40 concrete‑encased duct).
9. **CR‑114** no longer claims one‑diameter spacing: it cites the §6.3.2 90 % rule (18 × 0.578 in = 10.40 in vs 16.2 in) and notes the EDS‑26 5.4 heat balance has no spacing term.

## Not applied — item 3 would make the package non‑compliant

**CMP‑1 (the shop air compressor, served by B‑17) has "largest conductor accepted per terminal = 6", one terminal per phase** (equipment schedule; 26 24 16 2.2 and EDS‑26 3.3 make this a property of the equipment as procured, not subject to change). B‑17 is therefore already at its lug ceiling at #6; #4 Cu is not installable and UFC 3‑520‑01 3‑6.3.2's taper exception does not apply (nothing was upsized for voltage drop).

Because of that ceiling, F‑05 must satisfy SE‑1 1.043 + F‑05 + B‑17 2.347 ≤ 5, i.e. **F‑05 ≤ 1.610 %**. 3 × 500 kcmil Al gives 1.725 % and breaches the 5 % total; 3 × 600 kcmil Al gives 1.538 % and complies. With DP‑3 limited to 3 terminals, 600 kcmil Al is the cheapest compliant F‑05, so the package stands at **40,888 ft / $150,532.58** with **5** standardised large sizes (4/0, 300, 400, 500, 600 kcmil). I verified the alternative directly: swapping F‑05 to 500 kcmil Al on its own yields a DP‑3 chain of 5.12 %, i.e. a voltage‑drop hard‑family failure that would forfeit the whole cost score — a poor trade for the ≈$2,405 offered.