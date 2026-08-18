"""W5 — first KMP fit on D2, within-subject, against the W3/W4 baselines.

**Subject: D2_03**, declared before running and not chosen on results. Reasons:
the QC record calls it the best streams in the corpus; it is 58 segments / 58
conditions with no repeated or missing takes (unlike D2_02); it sits mid-stature
(1.5874 m); and it is on the frozen-α commit rule (unlike D2_05). It is the
subject least likely to confound a *first* fit with a corpus defect.

What this work order has to show, restated after W4
----------------------------------------------------
Not "is the error small". On this corpus the EE moves ~105 mm against the fist's
~620 mm, so absolute error is small for everyone and `dist` already sits near the
fixture noise floor. W4 sharpened the question into two concrete bars:

1. **Approach-window RMSE and `frac_err` against `dist`** (26.4 mm / 0.419
   pooled), not against `hold` and certainly not against naive-mean.
2. **The never-arrives rate.** `dist` fails to reach the fist on **64 %** of
   takes and `hold` on **99.6 %**. Closing the gap where a 1-D lookup cannot is
   the claim a learned map has to earn — and it is the one RMSE cannot see.

The perpendicular miss is deliberately *not* a headline: `dist` reaches 20.6 mm
against a contact-surface dispersion of 11.6–17.5 mm, so there is almost no room
to demonstrate a spatial win on that axis and a small improvement there would be
inside the metric's own noise floor.

Input ablation, riding along rather than ahead
-----------------------------------------------
Three input arms, because the frozen D2 spec and the D1 comparator are not the
same object and assuming they are would silently break the D1↔D2 delta:

* ``[sep]``            — 3-D, position only.
* ``[sep, closing]``   — 4-D, **the frozen D2 spec** (separation vector + scalar
  closing speed).
* ``[sep, vel3]``      — 6-D, separation + full velocity **vector**, which is what
  D1's ``in_posvel`` actually used. Carried for parity only.

All three take the raw derivative on the capture clock. **No stall repair**
(D2-9 #9): D2's ``dt`` is 4.167 ms median with one frame above 20 ms in the whole
corpus, and applying a D1-legacy smoother to a clean stream would be unpriced
smoothing on the channel that carries the timing claim.

Hold-subsampling policy
------------------------
W3 left open whether the policy is load-bearing for the *model* — it was not for
the baselines (`dist` moved 26.4 → 25.4 mm). The primary input arm is therefore
run under **both** policies here, so the question is answered rather than
assumed. Everything else uses the subsampled arm, and the policy is reported with
every number it touches.

Scored through BOTH metrics, on the same grids W3 and W4 used
---------------------------------------------------------------
``eval.d1_metrics`` on the contact-exclusive ``::SUB`` grid, and
``eval.d1_arrival`` on the contact-inclusive grid with the contact frame forced
in. Both modules unmodified. Baselines are recomputed inside the same folds
rather than copied from the W3/W4 JSONs, so every row in the output table comes
from one identical fold structure.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from eval import d1_arrival as A
from eval import d1_metrics as M
from experiments.d1_arrival import to_base
from experiments.d1_kmp import SUB, _tgt, comparators
from experiments.d2_arrival import demo12_sc, sc_index
from experiments.d2_baselines import demo12_d2
from experiments.dataset_d2 import load_d2
from experiments.features_d2 import TAU, featurize_take, subsample_hold
from kmp_core.reactive import correspondence_gmr_reference, fit_reactive_kmp

OUT = "notes/d2/kmp_w5.json"
SUBJECT = "D2_03"
BASELINES = ("hold", "const", "sched", "dist")

# KMP hyperparameters — taken unchanged from the D1 fit so the D1↔D2 delta is a
# corpus difference, not a tuning difference.  Tuning is deliberately NOT done
# here: a first fit tuned on the corpus it is evaluated on is not a first fit.
KMP_KW = dict(n_states=8, n_ref=120, lamda=1.0, lamda2=1.0,
              ref_builder=correspondence_gmr_reference)


def demo16(f: dict, m: dict | None = None, contact_inclusive: bool = False):
    """``(16, T)`` demo: rows 0:12 the shared layout, 12:15 τ·velocity vector,
    15 τ·closing speed.

    ``comparators`` and ``eval.d1_metrics`` read rows 0:3 and 6:9 only, so the
    extra rows are invisible to them and both run unchanged.
    """
    d = demo12_sc(f, m) if contact_inclusive else demo12_d2(f)
    n = d.shape[1]
    v3 = np.gradient(f["X"][:3], f["t_native"], axis=1) * TAU
    cs = (f["closing_mps"] * TAU)[None, :]
    if contact_inclusive:                       # pad the appended contact frame
        v3 = np.hstack([v3, v3[:, -1:]])
        cs = np.hstack([cs, cs[:, -1:]])
    return np.vstack([d, v3[:, :n], cs[:, :n]])


def in_sep(d):
    return d[6:9]


def in_sep_close(d):
    return np.vstack([d[6:9], d[15:16]])


def in_sep_vel3(d):
    return np.vstack([d[6:9], d[12:15]])


ARMS = {"kmp [sep]": in_sep,
        "kmp [sep,closing]": in_sep_close,
        "kmp [sep,vel3]": in_sep_vel3}


def run(subject: str = SUBJECT) -> dict:
    segs, meta = load_d2(subject)
    feats = [featurize_take(sg, m) for sg, m in zip(segs, meta)]
    demos_ex = [demo16(f) for f in feats]
    demos_sc = [demo16(f, m, contact_inclusive=True) for f, m in zip(feats, meta)]
    segs_sc = [A.scoring_seg(sg, m) for sg, m in zip(segs, meta)]

    cal = A.calibrate_contact_surface(meta)
    r_bar = cal["_r_bar"]

    policies = {}
    for f, d in zip(feats, demos_ex):
        idx, pol = subsample_hold(f)
        policies[id(d)] = idx
    demos_sub = [d[:, policies[id(d)]] for d in demos_ex]

    conditions = [(name, fn, "subsampled") for name, fn in ARMS.items()]
    conditions.append(("kmp [sep,closing] RAW-hold", in_sep_close, "raw"))

    rows_m = {c[0]: [] for c in conditions} | {b: [] for b in BASELINES}
    rows_a = {c[0]: [] for c in conditions} | {b: [] for b in BASELINES}

    n_takes = len(demos_ex)
    for i in range(n_takes):
        tr_sub = [demos_sub[j] for j in range(n_takes) if j != i]
        tr_raw = [demos_ex[j] for j in range(n_takes) if j != i]

        # ---- windowed metric: contact-EXCLUSIVE ::SUB grid (as W3) ----
        true = demos_ex[i][0:3, ::SUB]
        t_w = feats[i]["t_rel"][::SUB]
        cmp_w = comparators(tr_sub, demos_ex[i], true.shape[1])
        cmp_w["hold"] = np.zeros_like(true)
        for b in BASELINES:
            rows_m[b].append(M.score(cmp_w[b], true, t_w))

        # ---- arrival metric: contact-INCLUSIVE grid (as W4) ----
        sc = segs_sc[i]
        idx = sc_index(len(sc["t"]))
        t_pred = np.asarray(sc["t"], float)[idx]
        cmp_a = comparators(tr_sub, demos_sc[i], len(idx), idx=idx)
        cmp_a["hold"] = np.zeros((3, len(idx)))
        p0, R_base = feats[i]["p0"], feats[i]["R_base"]
        for b in BASELINES:
            rows_a[b].append(A.score_arrival(to_base(cmp_a[b], p0, R_base),
                                             t_pred, sc, meta[i], r_bar))

        for name, fn, policy in conditions:
            tr = tr_raw if policy == "raw" else tr_sub
            kmp, _ = fit_reactive_kmp(tr, fn, _tgt, **KMP_KW)

            s_w = fn(demos_ex[i])[:, ::SUB]
            pred_w = np.array([kmp.predict_mean(s_w[:, k])
                               for k in range(s_w.shape[1])]).T
            rows_m[name].append(M.score(pred_w, true, t_w))

            s_a = fn(demos_sc[i])[:, idx]
            pred_a = np.array([kmp.predict_mean(s_a[:, k])
                               for k in range(s_a.shape[1])]).T
            rows_a[name].append(A.score_arrival(to_base(pred_a, p0, R_base),
                                                t_pred, sc, meta[i], r_bar))

    names = [c[0] for c in conditions] + list(BASELINES)

    # The "common subset" must be taken over the conditions actually being
    # COMPARED.  Including `hold` makes it degenerate — `hold` never arrives on
    # any take by construction, so the intersection is empty and the
    # survivorship correction silently reports nothing.  The comparison that
    # matters is the KMP arms against `dist`, so the subset is built over those.
    compare = [c[0] for c in conditions] + ["dist"]
    common = [all(not rows_a[n][k]["never_arrives"] for n in compare)
              for k in range(n_takes)]
    common_all = [all(not rows_a[n][k]["never_arrives"] for n in names)
                  for k in range(n_takes)]

    return dict(
        test="W5 — first KMP fit on D2, within-subject",
        subject=subject, n_takes=n_takes,
        subject_choice=("declared before running: best streams in corpus, "
                        "58/58 conditions with no repeats or missing takes, "
                        "mid-stature, on the frozen-alpha commit rule"),
        frozen=dict(
            gate=("beat `dist` on approach-window RMSE/frac_err AND on the "
                  "never-arrives rate; `hold` is the floor, not the target"),
            hyperparameters="taken unchanged from the D1 fit; NOT tuned here",
            stall_repair="not applied (D2-9 #9); dt verified clean first",
            cross_stream_ceiling_ms=25.0,
            perp_not_headline=("dist already sits at 20.6 mm against a "
                               "contact-surface dispersion of 11.6-17.5 mm")),
        contact_surface=({k: v for k, v in cal.items()
                          if not k.startswith("_")}),
        windowed={n: M.aggregate(rows_m[n]) for n in names},
        arrival={n: A.aggregate_arrival(rows_a[n], common) for n in names},
        n_common=int(sum(common)),
        common_over=compare,
        n_common_incl_degenerate=int(sum(common_all)),
        common_note=("the common subset is taken over the KMP arms and `dist`; "
                     "including `hold` empties it, since `hold` never arrives "
                     "on any take"),
        # Per-take rows, so every aggregate above is auditable and the subset
        # can be recut without a re-run.
        rows=dict(windowed={n: rows_m[n] for n in names},
                  arrival={n: rows_a[n] for n in names},
                  common=common))


def main() -> int:
    res = run()
    Path("notes/d2").mkdir(parents=True, exist_ok=True)
    Path(OUT).write_text(json.dumps(res, indent=1, default=float))

    order = list(ARMS) + ["kmp [sep,closing] RAW-hold"] + list(BASELINES)
    print(f"W5 — first KMP fit, {res['subject']}, within-subject LOO "
          f"({res['n_takes']} takes)\n")
    print("windowed metric (approach window is the headline):")
    print(M.header())
    for n in order:
        print(M.fmt(n, res["windowed"][n]))

    print("\narrival metric (min g / perp defined on every take; dt only where "
          "the gap closes):")
    print(A.header())
    for n in order:
        print(A.fmt(n, res["arrival"][n]))
    print(f"\n  n_common (arriving under every KMP arm AND `dist`): "
          f"{res['n_common']} / {res['n_takes']}")
    print(f"  survivorship-corrected on that subset:")
    print(f"    {'condition':28s} {'dt ms':>7s} {'perp mm':>8s}")
    for n in order:
        a = res["arrival"][n]
        dt = a.get("dt_median_ms_common", float("nan"))
        pp = a.get("perp_median_mm_common", float("nan"))
        print(f"    {n:28s} {dt:+7.0f} {pp:8.1f}"
              if np.isfinite(dt) else
              f"    {n:28s} {'--':>7s} {pp:8.1f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
