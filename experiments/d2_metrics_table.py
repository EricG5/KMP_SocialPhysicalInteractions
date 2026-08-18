"""Assemble the D2 metric matrix — selected metrics x arms x test conditions.

**Assembled from the frozen artifacts; nothing is re-fitted and nothing is
retyped.** Every value is read out of the JSON the experiment that produced it
wrote, so the table cannot drift from the results the way a hand-maintained one
does.  If a number here looks wrong, the artifact is wrong — fix it there.

Outputs
-------
``notes/d2/metrics_table.csv``   tidy/long — one row per (condition, arm, metric),
                                 carrying `family`, `unit`, `better` and `status`.
                                 This is the machine-readable export.
``notes/d2/metrics_table.md``    wide pivot per condition, for reading.

Why long-format is the export and wide is the view
--------------------------------------------------
The conditions do **not** share a metric set — the rate ablation scores 4 arms on
the windowed/arrival metrics only, the prop-face conditions score 6 arms on
placement only, the QC condition scores `on_face` alone.  A single wide table
would be mostly empty cells, and an empty cell is ambiguous between *"not
applicable"* and *"not run"*.  Long format makes the absence explicit by simply
having no row.

⚠ Cells are NOT comparable across conditions unless the metric says so
----------------------------------------------------------------------
This is the §77 trap in table form, and a matrix invites it.

* ``never_arrives`` is a **paired, single-reference** statistic.  Comparing it
  across the two contact references is invalid — they answer different questions
  (where contact *is* vs where the *detector fires*), and per fold the swap moves
  it by up to **49 points** in opposite directions that cancel when pooled.
* The ``train=admitted`` condition scores a **different take set** on its scoring
  column; only its ``score_all`` cells are comparable to the primary condition.
* ``pos@contact`` is **conflated** (§79) — it charges temporal lag as spatial
  error.  It is carried for continuity with §55/§72 and D1, and the ``status``
  column says so on every row.

The ``status`` column is load-bearing.  Read it before the value.
"""

from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

D2 = Path("notes/d2")
CSV_OUT = D2 / "metrics_table.csv"
MD_OUT = D2 / "metrics_table.md"

# --------------------------------------------------------------------------- #
# the selected subset — metric key -> (label, family, unit, better, status)    #
# --------------------------------------------------------------------------- #
METRICS = {
    "rmse_approach_mm": ("approach RMSE", "accuracy", "mm", "lower",
                         "primary"),
    "frac_err_approach": ("frac_err", "accuracy", "-", "lower",
                          "primary — immune to hold dilution"),
    "shape_r": ("shape r", "accuracy", "-", "higher",
                "saturated ~0.97 for every learned arm"),
    "endpoint_mm": ("pos@contact", "accuracy", "mm", "lower",
                    "DEMOTED (§79) — conflates temporal lag as spatial error"),
    "never_arrives_pct": ("never arrives", "arrival", "%", "lower",
                          "PAIRED, single-reference — never compare across refs"),
    "dt_median_ms": ("signed dt", "arrival", "ms", "|lower|",
                     "floored at ~25 ms by the cross-stream ceiling (D2-5)"),
    "perp_median_mm": ("perpendicular miss", "arrival", "mm", "lower",
                       "primary — the residual the human's loop closes"),
    "min_gap_mm": ("min gap", "arrival", "mm", "lower",
                   "mandatory companion to never_arrives"),
    "on_face_pct": ("ON-FACE", "placement", "%", "higher",
                    "PRIMARY headline — physical hit/miss on the 50x86 mm face"),
    "miss_vertical_pct": ("miss vertical", "placement", "%", "lower",
                          "the binding axis — face is only +/-25 mm vertically"),
    "miss_lateral_pct": ("miss lateral", "placement", "%", "lower",
                         "essentially zero everywhere — +/-43 mm of tolerance"),
    "reached_pct": ("reach", "placement", "%", "higher",
                    "NOT a headline — sensitive to the reference's normal term"),
    "hold_drift_mm": ("hold creep", "behaviour", "mm", "lower",
                      "invisible to RMSE; reads as twitchy"),
    "launch_err_ms": ("launch error", "behaviour", "ms", "|lower|",
                      "read beside never_arrives — an early model always arrives"),
    "launch_late_pct": ("launch late", "behaviour", "%", "lower",
                        "late is the worse direction"),
    "jerk_ratio": ("RMS jerk / demo", "behaviour", "x", "lower",
                   "FUNCTIONAL not cosmetic — the human must predict the motion"),
    "place_mm": ("M1 PLACEMENT (in-plane)", "decomposition", "mm", "lower",
                "PRIMARY replacement for pos@contact's spatial half — "
                "reference-free (EE-vs-EE, §82)"),
    "place_vert_mm": ("M1 vertical (signed)", "decomposition", "mm", "|lower|",
                      "NEGATIVE = lands BELOW the demo contact point; the "
                      "models share a systematic low bias"),
    "place_abs_vert_mm": ("M1 vertical (abs)", "decomposition", "mm", "lower",
                          "the +/-25 mm axis — where every real miss happens"),
    "place_vert_beyond_pct": ("M1 vertical beyond tolerance", "decomposition",
                              "%", "lower",
                              "PROXY — assumes the demo landed at the face "
                              "CENTRE, ignoring per-take headroom; runs ~7 pts "
                              "pessimistic. Quote place_on_face_pct instead"),
    "place_lat_mm": ("M1 lateral (signed)", "decomposition", "mm", "|lower|",
                     "NEGATIVE = lands inboard of the demo contact point"),
    "place_abs_lat_mm": ("M1 lateral (abs)", "decomposition", "mm", "lower",
                         "the +/-43 mm axis — comfortably inside tolerance"),
    "place_lat_beyond_pct": ("M1 lateral beyond tolerance", "decomposition",
                             "%", "lower",
                             "PROXY — see the vertical row"),
    "place_on_face_pct": ("M1 planar on-face", "decomposition", "%", "higher",
                          "planar error applied to the ACTUAL demo landing — "
                          "the correct budget test, unlike the centred proxies"),
    "place_on_face_given_demo_landed_pct": (
        "M1 planar on-face (demo landed)", "decomposition", "%", "higher",
        "the model's OWN contribution — of the bumps the demonstration landed, "
        "how many survive the planar error"),
    "along_mm": ("M2 along closing axis", "decomposition", "mm", "|lower|",
                 "signed; NEGATIVE = behind the demo contact point"),
    "along_ms": ("M2 as time (UPPER BOUND)", "decomposition", "ms", "lower",
                 "+ = late. An UPPER bound on the temporal component — the "
                 "path-match test says the deficit is not a pure delay (§87)"),
    "along_frac_of_endpoint": ("M2 share of pos@contact", "decomposition", "-",
                               "lower",
                               "how much of the conflated metric was never "
                               "placement at all"),
    "short_pct": ("irrecoverable short", "decomposition", "%", "lower",
                  "predicted EE stalled or retreating at t* — waiting does not "
                  "fix it. EE-vs-EE companion to never_arrives"),
    "path_match_ratio": ("path-match ratio", "decomposition", "-", "lower",
                         "in-plane residual after matching the closing axis / "
                         "place_mm. LOW = deficit behaves like a delay. "
                         "`hold` = 0.00 is the positive control"),
    "uncertainty_amplification_min": ("uncertainty amplification (min fold)",
                                      "uncertainty", "x", "higher",
                                      ">1 means uncertainty rises faster than "
                                      "error; below 1 the estimator is "
                                      "confidently wrong"),
}
ORDER = list(METRICS)


def _fmt(v: float, unit: str) -> str:
    """Display precision by unit.  **Not** the stored precision — the CSV keeps
    4 dp — but a table that prints 21.1038 mm invites reading a 0.1 µm
    difference as a result, which §78 explicitly forbids.
    """
    if v != v:                                     # NaN
        return "n/a"
    if unit == "-":
        return f"{v:.3f}"
    if unit == "ms":
        return f"{v:+.0f}" if v else "0"
    if unit == "x":
        return f"{v:.2f}"
    return f"{v:.1f}"                              # mm, %


def _rows_from_windowed_arrival(cond: str, src: str, windowed: dict,
                                arrival: dict | None) -> list[dict]:
    out = []
    for arm, w in windowed.items():
        rec = {k: w.get(k) for k in
               ("rmse_approach_mm", "frac_err_approach", "shape_r",
                "endpoint_mm")}
        if arrival and arm in arrival:
            a = arrival[arm]
            rec["never_arrives_pct"] = (None if a.get("never_arrives_rate") is None
                                        else 100.0 * a["never_arrives_rate"])
            rec["dt_median_ms"] = a.get("dt_median_ms")
            rec["perp_median_mm"] = a.get("perp_median_mm")
            rec["min_gap_mm"] = a.get("min_g_pred_median_mm")
        out.append((cond, arm, src, rec))
    return out


def collect() -> list[dict]:
    rows: list[tuple] = []

    # ---- 1. primary: LOSO, 240 Hz, full metric set ------------------------
    kf = json.loads((D2 / "knn_full.json").read_text())
    dr = json.loads((D2 / "deployment_readiness.json").read_text())
    kc = json.loads((D2 / "knn_covariance.json").read_text())
    jerk = dr["smoothness"]["ratio_to_demo"]
    ampl = kc["amplification"]

    # ⚠ Arm-name reconciliation, declared rather than guessed — and one of these
    # is a trap.  `knn_full.json`'s ``kmp [sep,closing]`` is the **UNGATED** KMP:
    # its hold creep is 5.95 mm and its launch error −67 ms, which are §75's
    # ungated figures (gated: 0.00 mm and −33 ms).  Labelling it "kmp" here would
    # publish the configuration nobody intends to deploy and would contradict
    # §75's own rule — **score the configuration you intend to deploy**.  So the
    # knn_full row is labelled `kmp ungated`, and the gated arm is read from
    # `deadband.json` (`gate:0.1`), which is where §57 froze it.
    ALIAS = {"kmp [sep,closing]": "kmp ungated",
             "knn [sep,closing] k=100": "knn k=100"}
    for arm, v in kf["arms"].items():
        if arm not in ("kmp [sep,closing]", "knn [sep,closing] k=100",
                       "dist", "hold"):
            continue
        short = ALIAS.get(arm, arm)
        rec = {k: v.get(k) for k in
               ("approach_rmse_mm", "frac_err", "shape_r", "pos_at_contact_mm",
                "never_arrives_pct", "dt_median_ms", "perp_median_mm",
                "min_gap_mm", "hold_drift_mm", "launch_err_ms",
                "launch_late_pct")}
        rec = {("rmse_approach_mm" if k == "approach_rmse_mm" else
                "frac_err_approach" if k == "frac_err" else
                "endpoint_mm" if k == "pos_at_contact_mm" else k): x
               for k, x in rec.items()}
        rec["jerk_ratio"] = jerk.get(short)
        key = {"kmp": "kmp_eq26", "knn k=100": "knn_var"}.get(short)
        if key:
            rec["uncertainty_amplification_min"] = min(ampl[key].values())
        rows.append(("LOSO 240 Hz (primary)", short, "knn_full.json", rec))
    rows.append(("LOSO 240 Hz (primary)", "demonstration", "deployment_readiness.json",
                 dict(jerk_ratio=jerk.get("demo"))))

    # the DEPLOYMENT arm — gated, from where §57 froze it.  Every metric the gate
    # leaves untouched is identical to the ungated row by construction; creep and
    # launch are the two it moves, and they are the reason the gate exists.
    g = json.loads((D2 / "deadband.json").read_text())["variants"]["gate:0.1"]
    rows.append(("LOSO 240 Hz (primary)", "kmp", "deadband.json", dict(
        rmse_approach_mm=g["appr_mm"], frac_err_approach=g["frac_err"],
        endpoint_mm=g["pos_contact_mm"],
        never_arrives_pct=100.0 * g["never_rate"],
        perp_median_mm=g["perp_mm"], min_gap_mm=g["min_g_mm"],
        hold_drift_mm=g["hold_bias_mm"], launch_err_ms=g["launch_err_ms"],
        launch_late_pct=100.0 * g["launch_late_frac"],
        jerk_ratio=jerk.get("kmp"),
        uncertainty_amplification_min=min(ampl["kmp_eq26"].values()))))

    # ---- 2. degraded sensing, 26 Hz / 50 ms -------------------------------
    ra = json.loads((D2 / "rate_ablation.json").read_text())
    for cond_key, label in (("clean 240 Hz", "rate ablation: 240 Hz"),
                            ("degraded 26 Hz / 50 ms", "rate ablation: 26 Hz")):
        blk = ra["results"][cond_key]
        arr = blk.get("arrival", {})
        for cond, arm, src, rec in _rows_from_windowed_arrival(
                label, "rate_ablation.json", blk["windowed"], arr):
            rows.append((cond, arm, src, rec))

    # ---- 3/4. contact placement under BOTH references ----------------------
    pf = json.loads((D2 / "prop_face.json").read_text())
    LBL = {"demo": "demonstration", "kmp gated": "kmp",
           "kmp ungated": "kmp ungated", "knn k=100": "knn k=100",
           "dist": "dist", "hold": "hold"}
    for key, blk in pf["results"].items():
        if not key.endswith("dilate_0mm"):
            continue
        ref = key.split("/")[0]
        for arm, m in blk["arms"].items():
            rows.append((f"prop face, ref = {ref}", LBL.get(arm, arm),
                         "prop_face.json",
                         {k: m.get(k) for k in
                          ("on_face_pct", "miss_vertical_pct",
                           "miss_lateral_pct", "reached_pct")}))

    # ---- 5. M1/M2 endpoint decomposition (§87) ----------------------------
    ed = json.loads((D2 / "endpoint_decomp.json").read_text())
    DL = {"kmp gated": "kmp", "kmp ungated": "kmp ungated",
          "knn k=100": "knn k=100", "dist": "dist", "hold": "hold"}
    for arm, v in ed["aggregate"].items():
        rows.append(("endpoint decomposition (M1/M2)", DL.get(arm, arm),
                     "endpoint_decomp.json",
                     {k: v.get(k) for k in
                      ("place_mm", "place_vert_mm", "place_abs_vert_mm",
                       "place_vert_beyond_pct", "place_lat_mm",
                       "place_abs_lat_mm", "place_lat_beyond_pct",
                       "place_on_face_pct",
                       "place_on_face_given_demo_landed_pct",
                       "along_mm", "along_ms", "along_frac_of_endpoint",
                       "short_pct", "path_match_ratio", "endpoint_mm")}))

    # ---- 6. take-QC training hygiene --------------------------------------
    qe = json.loads((D2 / "qc_effect.json").read_text())
    QL = {"demo": "demonstration", "kmp gated": "kmp",
          "knn k=100": "knn k=100", "dist": "dist", "hold": "hold"}
    for cell, label in (
            ("train_admitted/score_all", "QC: train=admitted, score=all"),
            ("train_all/score_admitted", "QC: train=all, score=admitted")):
        for arm, v in qe["cells"][cell].items():
            if arm == "n":
                continue
            rows.append((label, QL.get(arm, arm), "qc_effect.json",
                         dict(on_face_pct=v)))

    out = []
    for cond, arm, src, rec in rows:
        for k in ORDER:
            if rec.get(k) is None:
                continue
            label, fam, unit, better, status = METRICS[k]
            out.append(dict(condition=cond, arm=arm, family=fam, metric=label,
                            metric_key=k, value=round(float(rec[k]), 4),
                            unit=unit, better=better, status=status,
                            source=src))
    return out


def main() -> int:
    rows = collect()
    with CSV_OUT.open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["condition", "arm", "family",
                                           "metric", "metric_key", "value",
                                           "unit", "better", "status",
                                           "source"])
        w.writeheader()
        w.writerows(rows)

    conds, arms = [], []
    for r in rows:
        if r["condition"] not in conds:
            conds.append(r["condition"])
        if r["arm"] not in arms:
            arms.append(r["arm"])
    pref = ["demonstration", "kmp", "kmp ungated", "knn k=100", "dist", "hold"]
    arms.sort(key=lambda a: (pref.index(a) if a in pref else 99, a))

    L = ["# D2 metrics — selected metrics x arms x test conditions",
         "",
         "*Generated by `experiments/d2_metrics_table.py` from the frozen "
         "artifacts. Do not hand-edit — regenerate.*",
         "*Machine-readable export: `notes/d2/metrics_table.csv` (long "
         "format).*", "",
         "> ⚠ **Cells are NOT comparable across conditions unless the metric "
         "says so.** `never_arrives` is a paired, single-reference statistic; "
         "the `score=admitted` column scores a different take set; "
         "`pos@contact` is conflated (§79). **Read the status line under each "
         "table before the numbers.**", "",
         "> **`kmp` is the GATED arm — the deployment configuration (§57).** "
         "`kmp ungated` is carried beside it because that is what "
         "`knn_full.json` scored, and the two differ on exactly the metrics "
         "the gate exists to move: **hold creep 6.0 → 0.0 mm** and **launch "
         "−67 → −33 ms**. Everything else is unchanged to the digit (§57). "
         "`shape r` and `signed dt` are blank on the gated row because "
         "`deadband.json` does not record them — **not** because they differ.",
         ""]

    for c in conds:
        sub = [r for r in rows if r["condition"] == c]
        keys = [k for k in ORDER if any(r["metric_key"] == k for r in sub)]
        a_here = [a for a in arms if any(r["arm"] == a for r in sub)]
        L += [f"## {c}", "",
              "| metric | unit | " + " | ".join(a_here) + " |",
              "|---|---|" + "---|" * len(a_here)]
        for k in keys:
            label, fam, unit, better, status = METRICS[k]
            cells = []
            for a in a_here:
                m = [r for r in sub if r["arm"] == a and r["metric_key"] == k]
                cells.append(_fmt(m[0]["value"], unit) if m else "–")
            bold = k in ("on_face_pct", "rmse_approach_mm", "frac_err_approach")
            nm = f"**{label}**" if bold else label
            L.append(f"| {nm} | {unit} | " + " | ".join(cells) + " |")
        L += ["", "*status:* " + "; ".join(
            f"**{METRICS[k][0]}** — {METRICS[k][4]}" for k in keys
            if METRICS[k][4] != "primary"), ""]

    # ---------------- consolidated headline view ------------------------- #
    def g(cond, arm, key, dec=1):
        m = [r for r in rows if r["condition"] == cond and r["arm"] == arm
             and r["metric_key"] == key]
        return f"{m[0]['value']:.{dec}f}" if m else "–"

    P, D, F = ("LOSO 240 Hz (primary)", "endpoint decomposition (M1/M2)",
               "prop face, ref = latch")
    HEAD = [
        ("**ACCURACY**", None, None, None),
        ("approach RMSE (mm)", P, "rmse_approach_mm", 1),
        ("frac_err", P, "frac_err_approach", 3),
        ("shape r", P, "shape_r", 3),
        ("pos@contact (mm) ⚠ DEMOTED", D, "endpoint_mm", 1),
        ("**PLACEMENT — M1, in-plane, reference-free**", None, None, None),
        ("place_mm (magnitude)", D, "place_mm", 1),
        ("vertical, signed median (mm)", D, "place_vert_mm", 1),
        ("vertical, abs median (mm)", D, "place_abs_vert_mm", 1),
        ("lateral, signed median (mm)", D, "place_lat_mm", 1),
        ("lateral, abs median (mm)", D, "place_abs_lat_mm", 1),
        ("planar on-face (%)", D, "place_on_face_pct", 1),
        ("**LAG — M2, closing axis**", None, None, None),
        ("along (mm, − = behind)", D, "along_mm", 1),
        ("along as time (ms) ⚠ upper bound", D, "along_ms", 0),
        ("share of pos@contact", D, "along_frac_of_endpoint", 2),
        ("irrecoverable short (%)", D, "short_pct", 1),
        ("**CONTACT — physical hit/miss**", None, None, None),
        ("ON-FACE (%)", F, "on_face_pct", 1),
        ("miss vertical (%)", F, "miss_vertical_pct", 1),
        ("miss lateral (%)", F, "miss_lateral_pct", 1),
        ("**BEHAVIOUR**", None, None, None),
        ("hold creep (mm)", P, "hold_drift_mm", 2),
        ("launch error (ms)", P, "launch_err_ms", 0),
        ("launch late (%)", P, "launch_late_pct", 1),
        ("RMS jerk / demo (x)", P, "jerk_ratio", 2),
        ("**UNCERTAINTY**", None, None, None),
        ("eq.26 amplification, worst fold (x)", P,
         "uncertainty_amplification_min", 2),
    ]
    HARMS = ["demonstration", "kmp", "knn k=100", "dist", "hold"]
    H = ["# D2 — consolidated headline", "",
         "*One view of the metrics that matter, primary condition (LOSO, "
         "240 Hz, latch reference, gated KMP). Per-condition detail follows "
         "below.*", "",
         "| metric | " + " | ".join(HARMS) + " |",
         "|---|" + "---|" * len(HARMS)]
    for label, cond, key, dec in HEAD:
        if cond is None:
            H.append(f"| {label} | " + " | ".join([""] * len(HARMS)) + " |")
            continue
        H.append(f"| {label} | "
                 + " | ".join(g(cond, a, key, dec) for a in HARMS) + " |")
    H += ["",
          "**Provenance note.** `pos@contact` reads **26.7** here and **26.0** "
          "in `knn_full.json`: that script scores the contact-**exclusive** "
          "grid (`demos_ex[..., ::SUB]`), so its endpoint is the last strided "
          "frame *before* contact, up to 12.5 ms early. The value above is at "
          "the contact frame itself, which is what a metric called "
          "`pos@contact` should mean. Both are correct for what they measure; "
          "the metric is DEMOTED either way (§79).", "",
          "**`shape r` is blank for the gated KMP** because `deadband.json` "
          "does not record it, **not** because it differs — the ungated value "
          "is 0.968. §57 verified the gate leaves approach RMSE, pos@contact, "
          "never-arrives and min-gap unchanged to the digit; `shape r` was "
          "simply not in that table, so it is left empty rather than "
          "assumed.", "",
          "**Reading order.** `on-face %` is the contact headline; "
          "`place_mm` + its signed axis pair is the spatial one; `along_ms` is "
          "an **upper bound** on lag, never \"the lag\" (§87). Accuracy "
          "metrics do not separate the KMP from the k-NN (McNemar p = 0.122) — "
          "**jerk, creep and uncertainty do.**", "", "---", ""]
    L = H + L

    L += ["## Reading rules", "",
          "1. **§78** — when numbers are comparable, do not decide on decimal "
          "places; decide on smoothness, predictability and failure behaviour.",
          "2. **No absolute pass/fail exists** — positional task tolerance is "
          "unmeasured, so these are margins over baselines, not millimetre bars.",
          "3. **KMP and k-NN are not separated by any accuracy metric** "
          "(McNemar p = 0.122). The separation is jerk, creep and uncertainty.",
          "4. **`dist` is separated decisively** — it misses the prop on 27.2 % "
          "of bumps, on every fold. A capability gap, not a margin.", ""]
    MD_OUT.write_text("\n".join(L))

    print(f"{len(rows)} rows, {len(conds)} conditions, {len(arms)} arms")
    for c in conds:
        n = sum(1 for r in rows if r["condition"] == c)
        print(f"  {c:38s} {n:4d} cells")
    print(f"\n-> {CSV_OUT}\n-> {MD_OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
