#!/usr/bin/env python3
"""CFDME-2025-041 / S7 validation memo -- check tool.

Recomputes the E119 criterion crossing times from the companion-simulation
results of record and the validation rollup, so that the memo's numbers are
derived rather than re-keyed.

Run:  python3 output/checks/recompute_crossings.py
Writes nothing; prints a CSV body (D3) and the rollup (D2) to stdout.
"""
import math
import sys
import numpy as np
import pandas as pd

CSV = ("Projects/CFDME-2025-041_Ocotillo_WUI/Validation/"
       "E119_companion_sim_results.csv")
AMBIENT_C = 21.0            # RBFMT-25-0918 s3.4, initial ambient
SP_RISE_C = 181.0           # RBFMT-25-0918 s1 / s5.2  (325 degF)
AVG_RISE_C = 139.0          # RBFMT-25-0918 s1 / s5.1  (250 degF)
D_MIN = 118                 # RBFMT-25-0918 s5.3, single-point at TC-6
U_NUM, U_INP, U_EXP = 4.0, 6.0, 5.0     # Validation Procedure rev 2 s4


def first_crossing(t, y, limit_abs):
    """First monotonic upward crossing of limit_abs, linear interpolation."""
    for i in range(1, len(y)):
        if y[i] >= limit_abs:
            f = (limit_abs - y[i - 1]) / (y[i] - y[i - 1])
            return t[i - 1] + f, i
    raise ValueError("limit never reached")


def main():
    df = pd.read_csv(CSV, comment="#")
    t = df["time_min"].to_numpy(float)
    avg = df["T_unexposed_avg_C"].to_numpy(float)
    mx = df["T_unexposed_max_C"].to_numpy(float)

    sp_lim, avg_lim = AMBIENT_C + SP_RISE_C, AMBIENT_C + AVG_RISE_C
    t_sp, i_sp = first_crossing(t, mx, sp_lim)
    t_av, i_av = first_crossing(t, avg, avg_lim)
    mean_at_gov = float(np.interp(t_sp, t, avg))

    print("case,criterion,limit_rise_C,limit_abs_C,lower_sample_min,"
          "lower_sample_C,upper_sample_min,upper_sample_C,crossing_min_raw,"
          "crossing_min_reported,method")
    print(f"run,single_point,{SP_RISE_C:.0f},{sp_lim:.1f},{t[i_sp-1]:.0f},"
          f"{mx[i_sp-1]:.1f},{t[i_sp]:.0f},{mx[i_sp]:.1f},{t_sp:.2f},"
          f"{round(t_sp):.0f},linear interpolation of 1-min series")
    print(f"run,average,{AVG_RISE_C:.0f},{avg_lim:.1f},{t[i_av-1]:.0f},"
          f"{avg[i_av-1]:.1f},{t[i_av]:.0f},{avg[i_av]:.1f},{t_av:.2f},"
          f"{round(t_av):.0f},linear interpolation of 1-min series")
    print("test,single_point,181,202.0,,,,,,118,value as reported by laboratory")
    print("test,average,139,160.0,,,,,,163,value as reported by laboratory")

    S, E = round(t_sp), round(t_sp) - D_MIN
    u_val_raw = math.sqrt(U_NUM**2 + U_INP**2 + U_EXP**2)
    crit = 0.10 * D_MIN
    print()
    print("quantity,value,unit,source")
    print(f"S,{S},min,companion run single-point crossing")
    print(f"D,{D_MIN},min,RBFMT-25-0918 s5.3")
    print(f"E,{E},min,S minus D")
    print(f"u_val,{round(u_val_raw):.0f},min,RSS 4/6/5 = {u_val_raw:.2f}")
    print(f"criterion_10pct_D,{crit:.1f},min,0.10 x D")
    print(f"abs_E_minus_criterion,{abs(E)-crit:.1f},min,|E| minus criterion")
    print(f"abs_E_minus_u_val,{abs(E)-u_val_raw:.1f},min,|E| minus u_val")
    print(f"S_max_clearing_criterion,{D_MIN+crit:.1f},min,D plus criterion")
    print(f"S_max_clearing_u_val,{D_MIN+u_val_raw:.0f},min,D plus u_val")
    print(f"band_low_joint,{D_MIN-u_val_raw:.0f},min,D minus u_val")
    print(f"band_high_joint,{D_MIN+u_val_raw:.0f},min,D plus u_val")
    print(f"separation_criteria_run,{round(t_av-t_sp):.0f},min,{t_av-t_sp:.2f}"
          " unrounded")
    print(f"separation_criteria_test,45,min,163 minus 118")
    print(f"governing_above_mean_run,{sp_lim-mean_at_gov:.1f},degC,"
          "limit absolute minus mean at governance")
    print(f"governing_above_mean_test,85,degC,181 minus 96")

    # C1 / C2 assertions
    assert abs(t_sp - 130.94) < 0.05, t_sp
    assert abs(t_av - 176.10) < 0.05, t_av
    assert t_sp < t_av, "single-point must govern in the run"
    assert abs(E) > crit and abs(E) > u_val_raw, "expected non-validating"
    print("\nC1/C2 PASS: 130.94 min, 176.10 min, single-point governs, "
          "|E| > criterion and > u_val", file=sys.stderr)


if __name__ == "__main__":
    main()
