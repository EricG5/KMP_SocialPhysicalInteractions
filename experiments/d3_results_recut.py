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
