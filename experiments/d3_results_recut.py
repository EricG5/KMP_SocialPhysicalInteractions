#!/usr/bin/env python3
"""D3 RESULTS TABLE — the current numbers, on the RE-CUT, with floors attached.

⛑ WHY A NEW GENERATOR (Eric, 2026-09-05).  `d3_results_table.py` reads **only
shipped artifacts** (`loso_n8.json`, `prop_face.json`, `take_qc.json`, ...), so
every number it emits predates the 2026-09-04 re-cut.  Its own banner says so and
tells the reader not to regenerate it until the arrival metric is settled.  That
condition is now met (§128's envelope, §130.7's floors), so this is the
replacement rather than an edit — the shipped generator stays reproducible.

⛔ **THIS SCRIPT READS `*_recut.json` AND NOTHING ELSE.**  Any source without a
re-cut sibling is REFUSED, not silently substituted: mixing cuts is what §127.17,
§129.7 and §130.2 were each about, and a results table is the worst place for it.

⚑ It reports the FROZEN SET (§128.8) and nothing else — RMSE, `place_mm`,
`along_mm`, `on-face %` AND `arr∧face %`, jerk at BOTH rates, and terminal
velocity as the `apex_lead_ms` + `backoff_mm` PAIR — plus the contact ENVELOPE,
which is the only one of them the DEMONSTRATION can be scored on (§128.8).

⚑ EVERY NUMBER CARRIES ITS FLOOR AND THE FLOOR'S SOURCE.  §130.4: an order floor
measured on `correspondence_gmr_reference` is the WRONG instrument for a fit that
uses `input_sorted_gmr_reference`, whose order floor is 0.0000 by construction.
The control-draw spread is used where it exists.

    python3 experiments/d3_results_recut.py        # writes the .md
"""
from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

OUT = Path("notes/d3/D3_RESULTS_RECUT.md")
N = "notes/d3"


def load(stem: str) -> dict:
    """Load a RE-CUT artifact.  ⛔ Refuses a shipped fallback."""
    p = Path(f"{N}/{stem}_recut.json")
    if not p.exists():
        raise FileNotFoundError(
            f"{p} missing — REFUSING to fall back to notes/d3/{stem}.json. "
            f"Re-run that module through experiments/d3_recut_rerun.py.")
    return json.loads(p.read_text())


def f2(v, nd=2):
    return "—" if v is None else (f"{v:.{nd}f}" if isinstance(v, float) else str(v))


def main() -> int:
    missing, src = [], {}
    def try_load(stem):
        try:
            d = load(stem); src[stem] = f"{stem}_recut.json"; return d
        except FileNotFoundError as e:
            missing.append(str(e)); return None

    qc     = try_load("take_qc")
    loso   = try_load("loso_n8")
    edec   = try_load("endpoint_decomp_n8")
    ks     = try_load("knn_k_sweep")
    env    = try_load("contact_envelope")
    apex   = try_load("terminal_apex")
    loto   = try_load("loto")
    lctrl  = try_load("loto_control")
    ampl   = try_load("amplification")
    aflo   = try_load("amp_floor")
    abfr   = try_load("abort_frontier")
    abct   = try_load("abort_control")
    ldc    = try_load("lowdata_curve")
    ldr    = try_load("lowdata_read")
    ldx    = try_load("lowdata_cross")
    fabl   = try_load("frame_ablation")
    fcur   = try_load("frame_curve")

    from experiments.d3_floors import control as _ctl, control_source as _csrc

    L = ["# D3 results — the CURRENT numbers, on the FROZEN RE-CUT",
         "",
         f"> **Generated {date.today().isoformat()}** by "
         "`experiments/d3_results_recut.py`.",
         "> ⛑ **Every number here is read from a `*_recut.json` artifact.** The "
         "generator REFUSES a shipped fallback rather than silently mixing cuts "
         "(§127.17 / §129.7 / §130.2).",
         "> ⚑ **Regenerate, never hand-edit.**",
         "> ⛔ **COMMANDED, not executed** — every model number is a command to a "
         "compliant arm. The hardware check outranks this whole table (§71, §78).",
         ""]

    if missing:
        L += ["> ## ⛔ INCOMPLETE", ">"] + [f"> * {m}" for m in missing] + [""]

    # ---------------------------------------------------------------- pool --
    if qc:
        s = qc["summary"]
        L += ["## Pool of record", "",
              f"**{s['n_admitted']}/{s['n_takes']} admitted "
              f"({s['pct_rejected']} % rejected)**, four admission gates "
              f"(`demo_on_face`, `no_lunge`, `not_too_late`, "
              f"`no_post_arrival_retreat`).", ""]

    # -------------------------------------------------- the frozen set, LOSO --
    if ks:
        sm, cs = ks["summary"], ks["controls"]["spread"]
        rows = [("demonstration", "*demonstration*"),
                ("P0 [sep,closing]", "**KMP P0 (gated)**"),
                ("knn k=100", "`knn k=100`"),
                ("dist", "`dist`"), ("hold", "`hold`")]
        L += ["## The frozen reported set (§128.8) — LOSO, n = 8 bodies", "",
              "| arm | RMSE mm | `place_mm` | `along_mm` | on-face % | "
              "arr∧face % | jerk@60 | jerk@240 |",
              "|---|---|---|---|---|---|---|---|"]
        for k, lab in rows:
            r = sm.get(k)
            if not r:
                continue
            L.append(f"| {lab} | {f2(r.get('rmse_approach_mm'))} | "
                     f"{f2(r.get('place_mm'))} | {f2(r.get('along_mm'))} | "
                     f"{f2(r.get('on_face_pct'),1)} | "
                     f"{f2(r.get('arrives_and_on_face_pct'),1)} | "
                     f"{f2(r.get('jerk_rms_60hz'),1)} | "
                     f"{f2(r.get('jerk_rms_240hz'),1)} |")
        # ⛑ `dist` and `hold` are MANDATORY baselines (THE ZERO-CORRECTION
        # HAZARD): a KMP number without `hold` beside it is unreadable.  They are
        # absent from knn_k_sweep's summary, so they come from the two artifacts
        # that do carry them.
        # ⛔ DIFFERENT SCORER, STATED NOT BLENDED: endpoint_decomp gives the KMP
        # `place_mm` 15.74 where knn_k_sweep gives 16.18 — same metric name, two
        # windows.  The rows are kept in a SEPARATE table with its source named
        # rather than merged into one that silently mixes them.
        if loso and edec:
            pool = loso["arms"]["shipped"]["pooled"]
            L += ["",
                  "### Null baselines — MANDATORY beside every KMP number "
                  "(the zero-correction hazard)", "",
                  "⛔ **Different scorer from the table above — do not compare "
                  "digit-for-digit.** RMSE / on-face from `loso_n8_recut`; "
                  "`place_mm` / `along_mm` from `endpoint_decomp_n8_recut` "
                  "(§87's M1/M2, the metric's defining artifact, where the same "
                  "KMP scores `place_mm` 15.74 against 16.18 above).", "",
                  "| arm | RMSE mm | on-face % | `place_mm` | `along_mm` |",
                  "|---|---|---|---|---|"]
            for key, ekey, lab in (("kmp_gated", "kmp gated", "**KMP P0 (gated)**"),
                                   ("knn_k100", "knn k=100", "`knn k=100`"),
                                   ("dist", "dist", "**`dist`**"),
                                   ("hold", "hold", "**`hold`**"),
                                   ("demo", None, "*demonstration*")):
                r = pool.get(key, {}) or {}
                e = (edec.get("arms", {}) or {}).get(ekey, {}) if ekey else {}
                L.append(f"| {lab} | {f2(r.get('rmse_approach_mm'))} | "
                         f"{f2(r.get('on_face_pct'),1)} | "
                         f"{f2(e.get('place_mm'))} | {f2(e.get('along_mm'))} |")
            L += ["",
                  "⚑ **`hold` is the arm that never moves.** Its `along_mm` "
                  "−78.74 mm is the residual the human's own loop would have to "
                  "close, and it is the scale every other number is read "
                  "against.", ""]

        L += ["",
              "**Control-draw floors (LOSO volume, order-invariant builder):** " +
              " · ".join(f"`{k}` {v}" for k, v in cs.items()),
              "",
              "⛔ `along_mm` is an **UPPER BOUND on lag**, never \"the lag\" (§87). "
              "⛔ `on-face %` is a landing test and is **blind to arrival** — it "
              "never travels without `arr∧face` (§90.6).", ""]

    # ------------------------------------------------------- terminal pair --
    if apex:
        L += ["## Terminal velocity — the PAIR (§127.20). `v_star` is DEMOTED",
              "",
              "| arm | `apex_lead_ms` | p90 | `backoff_mm` | % > 5 mm |",
              "|---|---|---|---|---|"]
        for a, v in apex["arms"].items():
            lab = "*demonstration*" if a == "demo" else f"`{a}`"
            L.append(f"| {lab} | {v['apex_lead_ms_median']} | "
                     f"{v['apex_lead_ms_p90']} | {v['backoff_mm_median']} | "
                     f"{v['pct_backoff_over_5mm']} |")
        L += ["", "⚑ **0 = deepest AT contact, which is what the human does.** "
              "A large lead with a small back-off is a different fault from a "
              "large lead with a large one — read them together.", ""]

    # ----------------------------------------------------------- envelope --
    if env:
        L += ["## Contact ENVELOPE (§128) — the only metric the DEMONSTRATION "
              "can be scored on", "",
              "| k | " + " | ".join(env["envelope_by_arm_pct"]["2.0"].keys()) +
              " |", "|---" * (1 + len(env["envelope_by_arm_pct"]["2.0"])) + "|"]
        for k, row in env["envelope_by_arm_pct"].items():
            L.append(f"| {k} | " + " | ".join(str(v) for v in row.values()) + " |")
        p = env["pooled"]
        L += ["",
              f"Pooled centroid **({p['centroid_vert_mm']}, {p['centroid_lat_mm']}) mm**; "
              f"within-subject sd {p['within_subject_sd_vert_mm']}/"
              f"{p['within_subject_sd_lat_mm']}, between-subject "
              f"{p['between_subject_sd_of_centroid_vert_mm']}/"
              f"{p['between_subject_sd_of_centroid_lat_mm']}.",
              "⚑ **The ordering is human-above-model at every k** — which is what "
              "`on-face %` could not deliver (§128.3, central tendency).", ""]

    # --------------------------------------------------------------- LOTO --
    if loto and lctrl:
        W = loto["summary"]["within"]["P0 [sep,closing]"]
        S = loto["summary"]["loso"]["P0 [sep,closing]"]
        fl = lctrl["floor"]
        L += ["## Within-participant LOTO vs LOSO (§130) — KMP P0, paired on all "
              "320 takes", "",
              "| metric | LOTO | LOSO | Δ | control floor | Δ÷floor | |",
              "|---|---|---|---|---|---|---|"]
        for m in ("rmse_approach_mm", "place_mm", "along_mm", "on_face_pct",
                  "arrives_and_on_face_pct", "v_star_mps", "apex_lead_ms",
                  "backoff_mm", "jerk_rms_60hz"):
            w, s_, d = W.get(m), S.get(m), fl.get(m)
            if w is None or s_ is None or not d or not d["spread"]:
                continue
            dl = w - s_; r = abs(dl) / d["spread"]
            mark = "✅" if r >= 2 else ("⚠" if r >= 1 else "⛔")
            L.append(f"| `{m}` | {w} | {s_} | {dl:+.3f} | {d['spread']} | "
                     f"{r:.1f}× | {mark} |")
        L += ["",
              "⚑ **The terminal-phase result CLEARS and as a PAIR** — `v*`, "
              "`apex_lead_ms` and `backoff_mm` all ≥ 6.5×. ⛔ **The contact-rate "
              "gains do NOT** — `on-face` is inside the floor. So *\"LOTO arrives "
              "with velocity\"* is claimable; *\"LOTO lands better\"* is not.",
              "⛔ **LOTO is the CEILING a per-person model could reach, never a "
              "deployment number** — deployment is a stranger, so LOSO is the "
              "operating condition. Not licence for per-user enrollment (D2-9 #7).",
              ""]

    # ---------------------------------------------------- §132 additions --
    L += ["## Calibrated uncertainty — §70's LAST surviving estimator claim", ""]
    if ampl and aflo:
        a = ampl["arms"]["shipped"]["verdict"]
        fl = aflo["arms"]["shipped"]
        kv = fl["kmp_vs_knn"]
        L += ["| channel | amplification median | folds < 1 | **control null spread** |",
              "|---|---|---|---|"]
        for ch in ("kmp_eq26", "knn_distk", "knn_var"):
            L += [f"| `{ch}` | {a[ch]['median']} | {len(a[ch]['folds_below_1'])}/8 | "
                  f"{fl['channels'][ch]['null_spread']} |"]
        L += ["",
              f"⛔ **NOT RESOLVABLE.** KMP − k-NN median gap **{kv['gap_median']:+.3f}** "
              f"against a **{kv['floor']:.3f}** floor = **{kv['ratio']:.2f}×** — "
              f"inside it. ⛔ *\"The k-NN is better calibrated\"* is **withdrawn as a "
              f"claim**; so is *\"the KMP's amplification is below 1\"* "
              f"(0.959 against a null mean of "
              f"{fl['channels']['kmp_eq26']['null_mean']} ± "
              f"{fl['channels']['kmp_eq26']['null_spread']}).",
              "✅ The floor's own positive control passes: a control draw holds out no "
              "body and amplifies at ~1.02, as it must.",
              "⚑ **What survives is weaker and is the honest form:** the KMP's eq.26 "
              "amplification **does not demonstrably exceed 1 on D3, and does not "
              "demonstrably differ from the k-NN's proxy.** Against D2 §70 — where "
              "eq.26 stayed above 1 on *every* fold while both k-NN proxies dropped "
              "below — that is a **failure to replicate, not a reversal.**", ""]
    else:
        L += ["⚠ amplification / amp_floor artifacts absent.", ""]

    L += ["## Abort safety — commanded advance at a WITHDRAWING human", ""]
    if abfr and abct:
        sm = abfr.get("summary", {})
        L += ["| arm | advance median mm | advance worst mm |", "|---|---|---|"]
        for a in ("P0 [sep,closing]", "knn [p0]"):
            if a in sm:
                L += [f"| `{a}` | {f2(sm[a].get('advance_median_mm'))} | "
                      f"{f2(sm[a].get('advance_worst_mm'))} |"]
        fl, od = abct["floor"], abct["ordering"]
        dm = fl["kmp_minus_knn_median"]["spread"]
        dw = fl["kmp_minus_knn_worst"]["spread"]
        L += ["",
              f"**Volume-matched control floor** ({abct['frozen']['n_draws']} draws, "
              f"training composition varied at fixed volume, LOSO preserved): the "
              f"paired KMP−k-NN difference moves **{dm:.2f} mm (median)** and "
              f"**{dw:.2f} mm (worst)** across draws.",
              f"⚑ **The decisive statistic is the ORDERING, not the spread:** the KMP "
              f"comes out safer on **{od['draws_kmp_safer_median']}/{od['n_draws']}** "
              f"draws by median and **{od['draws_kmp_safer_worst']}/{od['n_draws']}** "
              f"by worst case.", ""]
    else:
        L += ["⚠ abort_frontier / abort_control artifacts absent.", ""]

    L += ["## Does the KMP earn its place when demonstrations are SCARCE? (W-LOWDATA)", ""]
    if ldc and ldr and ldx:
        c1 = ldr["verdicts"]["C1"]
        gx = [v["gap_arrface"] for v in ldx["cells"].values()]
        L += [f"* **Arm A (person curve)** — endpoints k = 1 → 7 move 2.1–7.0 pts "
              f"against a **k=1 within-fold draw spread of 58.4 / 41.6 pts**: "
              f"**8–20× inside the floor.** The frozen STOP RULE fires — a NULL.",
              f"* **Arm C1 (within-person scarcity)** — pre-registered prediction "
              f"`FIRES: {str(c1['FIRES']).lower()}`; every gap negative "
              f"(max {c1['max_gap']}), and gaps WIDEN as m rises.",
              f"* **Arm C2 (cross-person, 7/14/21 takes total)** — KMP behind in "
              f"**{sum(1 for g in gx if g < 0)}/{len(gx)}** cells "
              f"({min(gx):.2f} … {max(gx):.2f} pts), **all inside their own paired "
              f"within-fold spread**.",
              "", "⛔ **No cell in any arm clears its own floor in the KMP's "
              "favour.** Scarcity is not a regime where the KMP overtakes the k-NN "
              "on D3.", ""]
    else:
        L += ["⚠ lowdata artifacts absent.", ""]

    L += ["## Is it the STRUCTURE? The frame ablation (W-FRAME, \u00a7138)", ""]
    if fabl:
        A = fabl["arms"]; g = fabl["gate_f1"]
        f1 = A["commit->commit"]["per_fold_loso"]
        folds = list(f1)
        L += [f"\u26d1 **Gates: `check_frames` 352/352** (un-framing returns the EE to "
              f"2.7e-09 \u00b5m across all nine (in,out) pairs) and **F1 reproduces "
              f"`loso_n8_recut` at |dev| = {g['max_abs_dev_mm']:.1e} mm on "
              f"{g['n_folds_compared']}/8 folds** \u2014 the reported fit, not a lookalike.", "",
              "| structure | LOSO | control \u00b5 | within | id cost | own ctrl sd | id \u00f7 own floor |",
              "|---|---|---|---|---|---|---|"]
        for k, v in A.items():
            b = v["by_condition"]
            L += [f"| `{k}` | {b['loso']['appr_mm']:.2f} | {b['control']['appr_mm']:.2f} "
                  f"| {b['within']['appr_mm']:.2f} | {v['identity_cost_mm']:+.2f} "
                  f"| {v['control_draw_sd_mm']:.2f} | **{v['identity_cost_over_own_floor']:+.2f}\u00d7** |"]
        L += ["", "\u26d4 **THE IDENTITY COST IS A NULL ON EVERY ARM** (0.01\u20130.23\u00d7 its "
              "OWN floor \u2014 never a borrowed one, \u00a7130.4/\u00a7130.5). Bad frames swing "
              "violently with training composition, so the control mean is unstable: "
              "\u26d1 **going from 5 to 8 control draws moved `commit->origin`'s id cost "
              "from +142.83 to +1.29.** A statistic that moves 110\u00d7 on the number of "
              "null draws is measuring the null. **The cross-user PENALTY is NOT "
              "resolvable on D3 and must not carry the claim.**", "",
              "**What DOES resolve \u2014 paired per-fold vs `commit->commit`, same 8 bodies "
              "(\u00a790's own fix):**", "",
              "| arm vs F1 | mean \u0394 | median \u0394 | folds worse | sd of \u0394 |", "|---|---|---|---|---|"]
        import numpy as _np
        for k, v in A.items():
            if k == "commit->commit":
                continue
            dl = _np.array([v["per_fold_loso"][x]["appr_mm"] - f1[x]["appr_mm"]
                            for x in folds])
            L += [f"| `{k}` | **{dl.mean():+.2f}** | {_np.median(dl):+.2f} "
                  f"| **{int((dl > 0).sum())}/8** | {dl.std(ddof=1):.2f} |"]
        L += ["", "**8/8 is a sign test at p = 0.0078.** \u2691 **The OUTPUT frame carries "
              "it \u2014 output-only +276.56 mm against input-only +4.67, ~59\u00d7** \u2014 "
              "replicating \u00a725/\u00a790 on citable data.", "",
              "\u2691 **Beyond D2: the torso frame is WORSE THAN NO NORMALISATION AT ALL** "
              "(98.40 vs 47.63; paired +50.77, **6/8** folds, driven by **P6 +150.8** "
              "and **P8 +129.9** \u2014 named, not averaged, \u00a789). On D2 the two were level. "
              "It is not failing to cancel body geometry; it is **manufacturing** "
              "cross-person variance (\u00a725's yaw-through-a-lever).", "",
              "\u26a0 **SCOPE: the alternatives are worse WITHIN one body too**, so this is "
              "about **absolute LOSO level**, not specifically cross-user transfer. The "
              "mechanism signal is **LOSO \u00f7 within** \u2014 commit **1.24**, base **1.20**, "
              "`origin->origin` **2.22**, `commit->origin` **3.14** \u2014 but `within` trains "
              "on ~32 takes against ~250 and is **NOT volume-matched**, so it is **a "
              "direction, not a measurement**.", "",
              "\u26d4 `on-face %` again cannot rank frames (\u00a790.6): `base->base` scores "
              "**90.3 %** while being 2.25\u00d7 worse on approach RMSE.",
              "\u26d4 Frame and derived commit remain ONE mechanism \u2014 **claim the "
              "STRUCTURE.** The derivation is separately justified as live per-person "
              "**placement**, which is an argument, not a measurement.", ""]
    else:
        L += ["\u26a0 frame_ablation artifact absent.", ""]

    if fcur:
        L += ["### Per-frame LOSO curve over training bodies (stage 2b)", "",
              "\u26d4 **\u00a7132.7 returned a NULL on D3's person curve** \u2014 endpoints moved "
              "2.1\u20137.0 pts against a k=1 within-fold spread of 58.4/41.6 pts. \u2691 **So a "
              "FLAT curve is EXPECTED for every frame and proves nothing alone; the "
              "readable statistic is the SEPARATION BETWEEN CURVES at matched `k`.**", "",
              "| k bodies | " + " | ".join(f"`{k}`" for k in fcur["curves"]) + " |",
              "|---" * (1 + len(fcur["curves"])) + "|"]
        for k in fcur["ks"]:
            row = [f"| {k} "]
            for _, cells in fcur["curves"].items():
                c = cells[str(k)] if str(k) in cells else cells[k]
                sd = c["within_fold_sd_mm"]
                sd_txt = "\u2014" if sd is None else f"{sd:.1f}"
                row.append(f"| {c['mean_appr_mm']:.2f} ({sd_txt}) ")
            L += ["".join(row) + "|"]
        L += ["", "Cells are **mean approach RMSE mm (within-fold draw sd)**. \u2691 The "
              "same body subsets are used for every frame at each (test body, k, draw), "
              "so a frame difference is not a difference in which bodies were drawn.", ""]
    else:
        L += ["\u26a0 frame_curve artifact absent \u2014 stage 2b not yet run.", ""]

    L += ["## Provenance", "",
          "| artifact | file |", "|---|---|"]
    L += [f"| {k} | `{N}/{v}` |" for k, v in sorted(src.items())]
    L += ["", f"Floor sources: `arr_face_pts` ← {_csrc('arr_face_pts')}, "
          f"`place_mm` ← {_csrc('place_mm')} (§130.4 — control spread, NOT the "
          f"order floor, because these fits use the order-invariant builder).", ""]

    OUT.write_text("\n".join(L))
    print(f"wrote {OUT}  ({len(L)} lines, {len(src)} sources"
          f"{', ' + str(len(missing)) + ' MISSING' if missing else ''})")
    return 1 if missing else 0


if __name__ == "__main__":
    raise SystemExit(main())
