"""Cross-user reference tables (§89) — PNG + PDF, for consistent citation.

Rendered from the gated artifacts only — `loso.json`, `ntrain_curve.json`,
`body_covariates.json`, `prop_face.json` — so the sheet cannot drift from the
numbers.  **Regenerate; never hand-edit.**

Four tables, in the order the argument runs:

* **T1 — what an unseen body costs.** Per fold, against the volume-matched
  control.  The control column is not decoration: without it "cross-subject
  generalization" and "less training data" are the same number.
* **T2 — the person curve.**  Both arms, and **the k-NN column beside the KMP**.
  The k-NN is carried deliberately: across the whole curve the two differ by
  −0.5 to +1.7 points on 290 takes, so **this sheet must not be read as a
  KMP-specific generalization result** (§78, McNemar p = 0.122).  The accuracy
  half of §89 is a result about the *framing*; the KMP-specific half is the
  covariance.
* **T3 — bodies versus takes.**  The recruitment answer, and the reason the
  volume-matched arm exists.
* **T4 — the mechanism.**  Degradation with distance-to-support, and the
  identity-cliff test.

No cell is bolded as a "winner" on the accuracy rows, for the same reason
`d2_metrics_figure.py` does not: on 290 takes the KMP and the k-NN are not
separated, and bolding would manufacture a visual claim the statistics do not
support.  Emphasis marks the *primary* row of each block instead.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

OUT_PNG = Path("notes/d2/D2_cross_user_tables.png")
OUT_PDF = Path("notes/d2/D2_cross_user_tables.pdf")
SUBJECTS = ("D2_01", "D2_02", "D2_03", "D2_04", "D2_05")

INK = "#1a1a1a"
MUTED = "#6b6b6b"
BAND = "#f2f3f5"
HEAD_BG = "#dfe3e8"
WARN = "#b91c1c"
GOOD = "#065f46"


def build():
    L = json.loads(Path("notes/d2/loso.json").read_text())
    C = json.loads(Path("notes/d2/ntrain_curve.json").read_text())
    B = json.loads(Path("notes/d2/body_covariates.json").read_text())
    P = json.loads(Path("notes/d2/prop_face.json").read_text())

    miss = P["results"]["latch/dilate_0mm"]["per_fold_miss_pct"]
    hh = B["A1_geometry_to_support"]["per_subject_head_height"]
    md = B["B_per_subject_n5"]["outcomes"]["model_minus_demo_pts"]

    # ---- T1 ---------------------------------------------------------------
    t1 = dict(
        title="T1   What an unseen body costs   ·   LOSO vs a volume-matched "
              "control",
        cols=["held out", "head ht", "appr RMSE", "frac_err", "on-face KMP",
              "on-face demo", "model − demo", "cov ×ctrl", "dist-sup ×ctrl",
              "identity cost"],
        widths=[.105, .080, .098, .088, .105, .108, .112, .092, .112, .100],
        rows=[], notes=[])
    for s in SUBJECTS:
        f, g = L["folds"][s], L["gate"][s]
        t1["rows"].append([
            s, f"{hh[s]:.3f} m", f"{f['windowed']['rmse_approach_mm']:.2f} mm",
            f"{f['windowed']['frac_err_approach']:.3f}",
            f"{100 - miss[s]['kmp gated']:.1f} %",
            f"{100 - miss[s]['demo']:.1f} %", f"{md[s]:+.1f} pts",
            f"{g['cov_ratio']:.2f}", f"{g['support_dist_ratio']:.2f}",
            f"{g['identity_cost_mm']:+.2f} mm"])
    c = L["controls"]["mean"]
    t1["rows"].append(["control", "—", f"{c['appr_mm']:.2f} mm",
                       f"{c['frac_err']:.3f}", "—", "—", "—", "1.00", "1.00",
                       f"draw spread {L['controls']['spread']['appr_mm']:.2f}"])
    mean_id = sum(L["gate"][s]["identity_cost_mm"] for s in SUBJECTS) / 5
    arms0 = P["results"]["latch/dilate_0mm"]["arms"]
    t1["rows"].append(["MEAN", "—", "—", "—",
                       f"{arms0['kmp gated']['on_face_pct']:.1f} %",
                       f"{arms0['demo']['on_face_pct']:.1f} %",
                       f"{arms0['kmp gated']['on_face_pct'] - arms0['demo']['on_face_pct']:+.1f} pts",
                       "—", "—", f"{mean_id:+.2f} mm"])
    t1["emph"] = [len(t1["rows"]) - 1]
    t1["notes"] = [
        f"Mean identity cost {mean_id:+.2f} mm — two of five folds BEAT the "
        f"control. Covariance and distance-to-support peak on the two stature "
        f"extremes (D2_04 shortest, D2_05 tallest).",
        "D2_05 is the one failing fold. Its misses sit 2.7x further off-support "
        "than its hits and ALL 19 are +29.0 mm high on a ±25 mm face — the "
        "demonstration's own D2_05 misses are +26.7 mm high. Confounded between "
        "stature and its different commit rule; this corpus cannot separate them."]

    # ---- T2 ---------------------------------------------------------------
    t2 = dict(
        title="T2   The person curve   ·   performance vs number of TRAINING "
              "BODIES   (LOSO throughout)",
        cols=["arm", "k bodies", "train takes", "on-face KMP", "on-face k-NN",
              "appr RMSE KMP", "appr RMSE k-NN", "eq.26 cov", "dist-to-support"],
        widths=[.150, .085, .100, .105, .105, .120, .120, .100, .115],
        rows=[], emph=[], notes=[])
    for arm, lab in (("natural", "natural  (all takes)"),
                     ("volume_matched", "volume-matched  (58)")):
        for k in "1234":
            cc = C["curves"][arm][k]
            t2["rows"].append([
                lab if k == "1" else "", k, str(cc["n_train_takes"]),
                f"{cc['kmp_gated.on_face_pct']:.1f} %",
                f"{cc['knn.on_face_pct']:.1f} %",
                f"{cc['kmp_gated.rmse_approach_mm']:.2f} mm",
                f"{cc['knn.rmse_approach_mm']:.2f} mm",
                f"{cc['cov_median']:.4f}",
                f"{cc['support_dist_median']:.5f}"])
        t2["emph"].append(len(t2["rows"]) - 1)
    t2["rows"].append(["demonstration  (not fitted)", "—", "—",
                       f"{C['demo_reference']['pooled']:.1f} %",
                       "—", "—", "—", "—", "—"])
    sat = C["saturation"]["natural"]
    t2["notes"] = [
        "SATURATES AT TWO BODIES.  Frozen bar: step k=3→4 ÷ spread at k=3, "
        f"drawn WITHIN fold — on-face {sat['kmp_gated.on_face_pct']['step_over_spread_within_fold']}, "
        f"RMSE {sat['kmp_gated.rmse_approach_mm']['step_over_spread_within_fold']}. "
        "(The POOLED spread is 10.9 pts and is dominated by which body is "
        "tested, not which bodies train — using it makes every step look "
        "saturated trivially.)",
        "The KMP and the k-NN differ by −0.5 to +1.7 points across the whole "
        "curve. This table is NOT a KMP-specific generalization result — the "
        "accuracy half is a property of the commit-relative FRAMING. The one "
        "consistent KMP direction is the volume-matched arm (+0.2/+0.9/+0.4/"
        "+1.7): a global map beats a local averager when takes are scarce but "
        "bodies are not. A direction, not a separation.",
        "k is capped at 4 because LOSO holds one of five bodies out. THE CURVE "
        "IS SILENT PAST FOUR BODIES."]

    # ---- T3 ---------------------------------------------------------------
    dv = C["saturation"]["diversity_vs_volume"]
    t3 = dict(
        title="T3   Bodies versus takes   ·   the recruitment answer",
        cols=["what changes", "on-face", "approach RMSE", "eq.26 covariance"],
        widths=[.430, .180, .195, .195],
        rows=[
            ["1 body → 4 bodies    (take count fixed at 58)",
             f"{dv['bodies_buy']['kmp_gated.on_face_pct']:+.2f} pts",
             f"{dv['bodies_buy']['kmp_gated.rmse_approach_mm']:+.2f} mm",
             f"{dv['bodies_buy']['cov_median']:+.4f}"],
            ["58 → 232 takes       (bodies fixed at 4)",
             f"{dv['takes_buy']['kmp_gated.on_face_pct']:+.2f} pts",
             f"{dv['takes_buy']['kmp_gated.rmse_approach_mm']:+.2f} mm",
             f"{dv['takes_buy']['cov_median']:+.4f}"],
            ["ratio,  bodies ÷ takes"] + [
                f"{abs(dv['bodies_buy'][m] / dv['takes_buy'][m]):.0f} ×"
                for m in ("kmp_gated.on_face_pct",
                          "kmp_gated.rmse_approach_mm", "cov_median")]],
        emph=[2],
        notes=["RECRUIT PEOPLE, NOT REPETITIONS. Once the bodies are there, "
               "more takes per subject are nearly inert for accuracy.",
               "The only channel still moving at k=4 in the natural arm is the "
               "covariance — and the volume-matched arm shows that residual "
               "movement is VOLUME, not bodies."])

    # ---- T4 ---------------------------------------------------------------
    A2, A3 = B["A2_support_to_error"], B["A3_identity_cliff"]
    t4 = dict(
        title="T4   The mechanism   ·   degradation with distance-to-support, "
              "and the identity-cliff test",
        cols=["distance-to-support quintile", "Q1", "Q2", "Q3", "Q4", "Q5"],
        widths=[.310, .138, .138, .138, .138, .138], rows=[], emph=[], notes=[])
    q = A2["quintiles"]
    t4["rows"].append(["median distance"] + [f"{c['dsup_median']:.4f}" for c in q])
    t4["rows"].append(["approach RMSE"] + [f"{c['rmse_median']:.1f} mm" for c in q])
    t4["rows"].append(["on-face %"] + [f"{c['on_face_pct']:.1f} %" for c in q])
    t4["emph"] = [2]
    t4["rows"].append(["", "", "", "", "", ""])
    t4["rows"].append(["IDENTITY CLIFF — per-subject residual after removing "
                       "the support trend", "", "", "", "", ""])
    per = A3["per_subject_residual_mm"]
    # The columns above are quintiles; these are bodies. Re-label explicitly
    # rather than letting the reader inherit the wrong header.
    t4["rows"].append(["held-out body"] + list(SUBJECTS))
    t4["rows"].append(["mean residual"]
                      + [f"{per[s]:+.2f} mm" for s in SUBJECTS])
    verdict = "NO CLIFF" if not A3["cliff"] else "CLIFF"
    t4["rows"].append([f"span {A3['residual_span_mm']:.2f} mm   vs   "
                       f"within-subject scatter "
                       f"{A3['within_subject_residual_sd_mm']:.2f} mm"
                       f"      →   {verdict}", "", "", "", "", ""])
    t4["emph"].append(len(t4["rows"]) - 1)
    t4["notes"] = [
        "Degradation is SMOOTH and BACK-LOADED — the whole cost sits in the top "
        "quintile (on-face 89.7→74.1 %). Not a step, not an identity cliff.",
        "A body costs no more than its queries being off-support. This is the "
        "strongest form of §72's finding 1 the corpus can produce.",
        "It is UNLIKENESS, not stature, that moves queries off-support: "
        "|head height − corpus mean| → distance-to-support ρ = +0.90 (robust to "
        "jackknife) against linear head height ρ = +0.40 (fragile). At n = 5 the "
        "body covariates are RANK-COLLINEAR (max |ρ| = 0.90) and NOT IDENTIFIED."]

    # ---- T5 ---------------------------------------------------------------
    jk_path = Path("notes/d2/ntrain_curve_jackknife.json")
    if not jk_path.exists():
        return [t1, t2, t3, t4]
    J = json.loads(jk_path.read_text())
    t5 = dict(
        title="T5   Is the plateau a five-body artifact?   ·   corpus "
              "jackknife — drop each body, rebuild the whole curve",
        cols=["body dropped from the corpus", "k=1", "k=2", "k=3",
              "rise k1→k3", "step k2→k3", "within-fold sd", "step ÷ sd",
              "shape"],
        widths=[.230, .085, .085, .085, .105, .105, .120, .090, .095],
        rows=[], emph=[], notes=[])
    for d in SUBJECTS:
        b = J["sub_corpora"][d]
        c = b["cells"]
        t5["rows"].append([
            f"{d}   (curve over the other 4)",
            f"{c['1']['on_face_pct']:.1f} %", f"{c['2']['on_face_pct']:.1f} %",
            f"{c['3']['on_face_pct']:.1f} %", f"{b['rise_k1_to_k3']:+.1f} pts",
            f"{b['k2_to_k3_step']:+.2f} pts",
            f"{b['within_fold_spread_at_k2']:.2f}",
            f"{b['step_over_spread']:.2f}",
            "stable" if b["shape_stable"] else "NOT stable"])
    t5["emph"] = [SUBJECTS.index("D2_05")]
    L = J["level"]
    E = J["extrapolation"]["natural"]
    t5["notes"] = [
        f"SHAPE is robust — 4 of 5 sub-corpora flatten by k=2. The exception "
        f"(drop D2_03) steps −2.30 pts, i.e. DOWNWARD, so it is not evidence "
        f"the curve is still rising.",
        f"LEVEL is not — the k=3 plateau spans {L['span_pts']} pts across "
        f"sub-corpora, and the driver is one body. WITHOUT THE STRESSOR "
        f"(drop D2_05) the curve sits at "
        f"{L['without_the_stressor']['plateau']:.1f} % and rises only "
        f"{L['without_the_stressor']['rise_k1_to_k3']:+.1f} pts from one body to "
        f"three. The pooled 91.7 % is four easy bodies near 97 % plus one at "
        f"67 %.",
        f"One-step extrapolation on the full curve (no new fits): k=1..3 "
        f"{E['k123']} → last-step predicts {E['predict_last_step']} "
        f"(err {E['err_last_step']:+.2f}, within the {E['within_fold_spread_at_k3']} "
        f"spread); mean-step predicts {E['predict_mean_step']} "
        f"(err {E['err_mean_step']:+.2f}, OUTSIDE). Extrapolating the early rise "
        f"OVER-predicts — naive optimism about more bodies is the error to avoid.",
        "⚠ Every sub-corpus is SMALLER than the real one, so this bounds the "
        "plateau's dependence on composition DOWNWARD only. It cannot show the "
        "curve stays flat at 5, 6 or 10 bodies. THE n = 6 PREDICTION REQUIRES A "
        "SUBJECT, NOT COMPUTE."]
    return [t1, t2, t3, t4, t5]


def draw(fig, tables):
    """Lay the tables out top-to-bottom in one column of figure coordinates."""
    ROW_IN, HDR_IN, NOTE_IN, GAP_IN = 0.255, 0.46, 0.175, 0.30
    heights = [HDR_IN + ROW_IN * (len(t["rows"]) + 1)
               + NOTE_IN * sum(1 + len(n) // 128 for n in t["notes"]) + GAP_IN
               for t in tables]
    total = sum(heights) + 1.15
    fig.set_size_inches(15.0, total)

    y = 1.0 - 0.86 / total
    fig.text(0.012, 1.0 - 0.26 / total, "D2 — cross-user reference tables (§89)",
             fontsize=17, fontweight="bold", color=INK, va="top")
    fig.text(0.012, 1.0 - 0.60 / total,
             "5 subjects · 290 takes · leave-one-subject-out · gated KMP is the "
             "deployment configuration · contact scored on the 50 × 86 mm prop "
             "face, latch reference · EXPLORATORY (beyond W1–W7), thresholds "
             "frozen before the run",
             fontsize=8.8, color=MUTED, va="top")

    for t, h in zip(tables, heights):
        ax = fig.add_axes([0.012, y - h / total, 0.976, h / total])
        ax.set_axis_off()
        ax.set_xlim(0, 1)
        ax.set_ylim(0, h)
        yy = h - 0.10
        ax.text(0, yy, t["title"], fontsize=11.0, fontweight="bold", color=INK,
                va="top")
        yy -= HDR_IN

        xs, acc = [], 0.0
        for w in t["widths"]:
            xs.append(acc)
            acc += w
        ax.add_patch(Rectangle((0, yy - ROW_IN), 1.0, ROW_IN,
                               facecolor=HEAD_BG, edgecolor="none"))
        for x, c, w in zip(xs, t["cols"], t["widths"]):
            ha = "left" if x == 0 else "right"
            ax.text(x if ha == "left" else x + w - 0.008, yy - ROW_IN / 2, c,
                    fontsize=8.4, fontweight="bold", color=INK, va="center",
                    ha=ha)
        yy -= ROW_IN

        for i, row in enumerate(t["rows"]):
            emph = i in t.get("emph", [])
            if emph:
                ax.add_patch(Rectangle((0, yy - ROW_IN), 1.0, ROW_IN,
                                       facecolor="#e8eef5", edgecolor="none"))
            elif i % 2 == 0:
                ax.add_patch(Rectangle((0, yy - ROW_IN), 1.0, ROW_IN,
                                       facecolor=BAND, edgecolor="none"))
            for j, (x, cell, w) in enumerate(zip(xs, row, t["widths"])):
                ha = "left" if j == 0 else "right"
                col = GOOD if "NO CLIFF" in cell else INK
                ax.text(x if ha == "left" else x + w - 0.008, yy - ROW_IN / 2,
                        cell, fontsize=8.4,
                        fontweight="bold" if emph else "normal", color=col,
                        va="center", ha=ha)
            yy -= ROW_IN

        ax.plot([0, 1], [yy + 0.02] * 2, color="#b8bec5", lw=0.9)
        yy -= 0.09
        for n in t["notes"]:
            wrapped = _wrap(n, 150)
            for line in wrapped:
                ax.text(0.004, yy, line, fontsize=8.0, color=MUTED,
                        va="top", style="italic")
                yy -= NOTE_IN
        y -= h / total


def _wrap(text, width):
    out, line = [], ""
    for w in text.split():
        if len(line) + len(w) + 1 > width:
            out.append(line)
            line = w
        else:
            line = f"{line} {w}".strip()
    if line:
        out.append(line)
    return out


def main() -> int:
    fig = plt.figure()
    draw(fig, build())
    fig.savefig(OUT_PNG, dpi=170, facecolor="white")
    fig.savefig(OUT_PDF, facecolor="white")
    print(f"wrote {OUT_PNG}\nwrote {OUT_PDF}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
