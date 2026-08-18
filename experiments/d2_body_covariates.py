"""Does BODY GEOMETRY reach a commit-relative model, and which measurement matters?

Beyond W1-W7, so the corpus-fatigue rule binds: definitions and thresholds are
frozen into the output JSON before the run, and the exploratory status travels
with the numbers.  Runs entirely off the frozen prediction cache behind a
**reproduction gate** — nothing is refitted, so no number here can drift from the
shipped tables (pattern earned in section 88).

The question
-------------
The model frame is commit-relative from achieved FK, so stance, standoff and yaw
cancel **by construction**.  The natural reading of that is *"body geometry has
been designed out, so arm length and stature do not matter"*.  That reading is
too strong, and the corpus can say why.

Body geometry reaches the model through exactly two channels:

1. **Where the commit was PLACED.** The recorded rule is
   ``P_floor(torso) + alpha * head_height * up - d * u_horiz + delta`` with alpha
   frozen — so **head height is inside the geometry**, it has simply moved from
   the model input to the offer placement.  Section D2-6 already showed the functional
   form is wrong (preferred bump height is uncorrelated with stature,
   r = -0.081 across 256 mm).
2. **The SHAPE of the fist trajectory in that frame** — the single channel the
   invariant permits (D2-9 #7).  A different body reaching to the same offer
   traces a different path to it.

So the question is not *"does the frame cancel the body"* but *"what does the
uncancelled remainder cost, and is it predictable?"*  That decomposes into a
three-step chain, and each step has a different amount of power behind it:

* **A1** — does body geometry move queries OFF-SUPPORT?  (n = 290 takes)
* **A2** — does distance-to-support predict ERROR?  (n = 290, within-subject
  blocked)
* **A3** — is there an IDENTITY CLIFF left over: a per-subject penalty that
  distance-to-support does not explain?  (n = 290, per-subject intercepts)
* **B**  — which per-subject covariate orders the folds?  (**n = 5** — a
  direction, never a coefficient)

THE POWER ASYMMETRY IS THE POINT
---------------------------------
Steps A1-A3 have 290 takes and are answerable.  Step B has **five bodies** and is
not: with n = 5 the tightest two-sided exact permutation p available is 2/120 =
0.017, and any rho below a perfect ordering is unreadable.  Step B is therefore
run as an **exact** permutation test over all 120 orderings — not an asymptotic
one, which would report confident nonsense at this n — and reported as a
direction with its exact p attached.  **A rank correlation at n = 5 is a
hypothesis for subjects 6-10, not a finding.**

Both section 23 confound guards are mandatory and are applied: a de-tautologised
target and within-subject blocking.  Where a covariate is partly task-determined
rather than anthropometric (``fist_travel_mm`` carries standoff and commit
placement, not only arm length), it is flagged in the output rather than quietly
regressed.

WHAT CANNOT BE ANSWERED, AND WHY IT IS THE IMPORTANT ONE
----------------------------------------------------------
``functional_reach_mean`` is **BLOCKED at the export** (section 65): the calibration
bags shipped without writer segments, so the C1 fit cannot run.  Section 22 found
reach *shape* to be **orthogonal to stature** — a subject at median stature failed
by a reach-shape anomaly no anthropometric scalar predicted.  So the one covariate
independently identified as load-bearing is exactly the one this corpus cannot
test, and **head height must not be substituted for it** — that would manufacture
a null.

Run::

    python3 -m experiments.d2_body_covariates
"""

from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

import numpy as np

CACHE = Path("notes/d2/predictions")
OUT = "notes/d2/body_covariates.json"
SUBJECTS = ("D2_01", "D2_02", "D2_03", "D2_04", "D2_05")
ARM = "kmp_gated"

# Per-subject calibration step 2 — the INDEPENDENT measurement of preferred bump
# height, and the instrument that falsified alpha's functional form (D2-6).
OWN_ALPHA = {"D2_01": 0.7320, "D2_02": 0.6829, "D2_03": 0.7211,
             "D2_04": 0.7107, "D2_05": 0.6128}
ALPHA_USED = {s: 0.7128 for s in SUBJECTS} | {"D2_05": 0.6339}

FROZEN = dict(
    status="EXPLORATORY — beyond W1-W7; frozen before the run",
    question=("does body geometry reach a COMMIT-RELATIVE model, and which "
              "per-subject measurement would reduce the residual?"),
    chain=["A1 body geometry -> distance-to-support (n=290)",
           "A2 distance-to-support -> error (n=290, within-subject blocked)",
           "A3 residual identity cliff beyond support distance (n=290)",
           "B  per-subject covariate -> fold performance (n=5, DIRECTION ONLY)"],
    guards=("section 23, both mandatory: de-tautologised target AND within-subject "
            "blocking on every 'does X explain Y' claim"),
    n5_rule=("EXACT permutation over all 120 orderings, not asymptotic. Tightest "
             "available two-sided p is 2/120 = 0.0167. A rank correlation at "
             "n=5 is a HYPOTHESIS for subjects 6-10, never a finding."),
    cliff_criterion=("an identity cliff is claimed only if per-subject mean "
                     "RESIDUAL error (after removing the support-distance trend) "
                     "spans more than the within-subject residual sd — i.e. the "
                     "body costs more than its queries being off-support"),
    blocked=("functional_reach_mean is BLOCKED at the export (section 65). Reach SHAPE "
             "is orthogonal to stature (section 22), so head height MUST NOT be "
             "substituted — the proxy would manufacture a null."),
    tautology_flags=dict(
        fist_travel_mm="carries standoff and commit placement, not only arm length",
        head_height_per_take="live Hat_Observed z; varies within subject with posture",
        support_distance="computed UNDER LOSO, so the subject's own body is absent"),
    reproduction_gate="per-take rows must reproduce prop_face.json on-face % per arm",
)


# --------------------------------------------------------------------------
def spearman(x, y) -> float:
    x, y = np.asarray(x, float), np.asarray(y, float)
    rx = np.argsort(np.argsort(x)).astype(float)
    ry = np.argsort(np.argsort(y)).astype(float)
    rx -= rx.mean()
    ry -= ry.mean()
    d = np.sqrt((rx ** 2).sum() * (ry ** 2).sum())
    return float((rx * ry).sum() / d) if d else 0.0


def exact_perm_p(x, y) -> tuple:
    """Two-sided exact permutation p for Spearman rho.  Only sane for tiny n."""
    rho = spearman(x, y)
    y = np.asarray(y, float)
    null = [abs(spearman(x, y[list(p)]))
            for p in itertools.permutations(range(len(y)))]
    return rho, float(np.mean(np.array(null) >= abs(rho) - 1e-12))


def blocked_spearman(x, y, groups) -> dict:
    """Within-subject blocked association — section 23's second mandatory guard.

    Centres both variables inside each subject before correlating, so a
    between-person mean difference cannot masquerade as an association.
    """
    x, y = np.asarray(x, float), np.asarray(y, float)
    xc, yc = x.copy(), y.copy()
    for g in set(groups):
        m = np.array([gg == g for gg in groups])
        xc[m] -= xc[m].mean()
        yc[m] -= yc[m].mean()
    return dict(pooled=spearman(x, y), within=spearman(xc, yc),
                n=int(len(x)),
                read=("pooled MINUS within is the part carried by per-person "
                      "means; a claim needs the WITHIN number"))


# --------------------------------------------------------------------------
def load_takes() -> list:
    rows = []
    for s in SUBJECTS:
        takes = json.loads((CACHE / f"{s}_takes.json").read_text())
        z = np.load(CACHE / f"{s}.npz")
        seg = z["w_segment_idx"]
        for t in takes:
            m = seg == t["segment_idx"]
            rows.append(dict(
                subject=s, segment_idx=int(t["segment_idx"]),
                head_height=float(t["head_height"]),
                standoff_m=float(t["standoff_m"]),
                fist_travel_mm=float(t["fist_travel_mm"]),
                ee_travel_mm=float(t["ee_travel_mm"]),
                d_realized_mm=float(t["d_realized_mm"]),
                delta_norm_mm=float(np.linalg.norm(t["delta_vec_mm"])),
                dsup_median=float(np.median(z["w_dsup"][m])),
                dsup_p90=float(np.percentile(z["w_dsup"][m], 90)),
                cov_median=float(np.median(z["w_var"][m])),
                rmse_approach_mm=float(t["windowed"][ARM]["rmse_approach_mm"]),
                frac_err=float(t["windowed"][ARM]["frac_err_approach"]),
                demo_rmse_ref=float(t["windowed"]["demo"]["hold_approach_mm"]),
            ))
    return rows


def attach_on_face(rows) -> dict:
    """Join the frozen prop-face landing result, and gate on reproducing it."""
    P = json.loads(Path("notes/d2/prop_face.json").read_text())
    pt = P["per_take"]["latch"]
    key = {a: {(r["subject"], r["segment_idx"]): r for r in v}
           for a, v in pt.items()}
    for r in rows:
        k = (r["subject"], r["segment_idx"])
        r["margin_mm"] = float(key["kmp gated"][k]["margin_mm"])
        r["on_face"] = bool(r["margin_mm"] >= 0)
        r["demo_margin_mm"] = float(key["demo"][k]["margin_mm"])

    checks = []
    for arm, col in (("kmp gated", "margin_mm"), ("demo", "demo_margin_mm")):
        here = 100.0 * np.mean([r[col] >= 0 for r in rows])
        ship = P["results"]["latch/dilate_0mm"]["arms"][arm]["on_face_pct"]
        checks.append(dict(arm=arm, shipped=round(ship, 4), here=round(here, 4),
                           ok=bool(abs(here - ship) < 1e-6)))
    return dict(checks=checks, passed=all(c["ok"] for c in checks))


# --------------------------------------------------------------------------
def step_a1(rows) -> dict:
    """Does body geometry move queries off-support?"""
    g = [r["subject"] for r in rows]
    out = {}
    for cov in ("head_height", "fist_travel_mm", "standoff_m",
                "d_realized_mm", "delta_norm_mm"):
        out[cov] = blocked_spearman([r[cov] for r in rows],
                                    [r["dsup_median"] for r in rows], g)
    per = {s: float(np.median([r["dsup_median"] for r in rows
                               if r["subject"] == s])) for s in SUBJECTS}
    hh = {s: float(np.median([r["head_height"] for r in rows
                              if r["subject"] == s])) for s in SUBJECTS}
    mean_h = float(np.mean(list(hh.values())))
    dev = {s: abs(hh[s] - mean_h) for s in SUBJECTS}
    rho_lin, p_lin = exact_perm_p([hh[s] for s in SUBJECTS],
                                  [per[s] for s in SUBJECTS])
    rho_dev, p_dev = exact_perm_p([dev[s] for s in SUBJECTS],
                                  [per[s] for s in SUBJECTS])
    return dict(
        per_take=out,
        per_subject_dsup=per, per_subject_head_height=hh,
        corpus_mean_head_height=mean_h,
        head_height_linear=dict(rho=rho_lin, exact_p=p_lin, n=5),
        head_height_deviation=dict(rho=rho_dev, exact_p=p_dev, n=5),
        read=("the DEVIATION form is the mechanism-appropriate one: a LOSO fold's "
              "queries go off-support when the held-out body is UNLIKE the four "
              "training bodies, which is a distance from the corpus centre, not a "
              "height. A linear-in-stature test is the wrong null shape."))


def step_a2(rows) -> dict:
    """Does distance-to-support predict error?  Both guards applied."""
    g = [r["subject"] for r in rows]
    out = {}
    for tgt in ("rmse_approach_mm", "frac_err", "margin_mm"):
        out[tgt] = blocked_spearman([r["dsup_median"] for r in rows],
                                    [r[tgt] for r in rows], g)
    d = np.array([r["dsup_median"] for r in rows])
    e = np.array([r["rmse_approach_mm"] for r in rows])
    q = np.quantile(d, [0, .2, .4, .6, .8, 1.0])
    bins = []
    for i in range(5):
        m = (d >= q[i]) & (d <= q[i + 1] if i == 4 else d < q[i + 1])
        if m.sum():
            bins.append(dict(quintile=i + 1, n=int(m.sum()),
                             dsup_median=float(np.median(d[m])),
                             rmse_median=float(np.median(e[m])),
                             on_face_pct=float(100.0 * np.mean(
                                 [r["on_face"] for r, mm in zip(rows, m) if mm]))))
    return dict(associations=out, quintiles=bins,
                read=("the quintile table is the SHAPE test — smooth monotone "
                      "degradation is the architecture's claim; a step is not"))


def step_a3(rows) -> dict:
    """Identity cliff: per-subject residual after removing the support trend."""
    d = np.array([r["dsup_median"] for r in rows])
    e = np.array([r["rmse_approach_mm"] for r in rows])
    A = np.vstack([np.ones_like(d), d]).T
    coef, *_ = np.linalg.lstsq(A, e, rcond=None)
    res = e - A @ coef
    per = {s: float(np.mean([rr for rr, r in zip(res, rows)
                             if r["subject"] == s])) for s in SUBJECTS}
    within_sd = float(np.mean([np.std([rr for rr, r in zip(res, rows)
                                       if r["subject"] == s])
                               for s in SUBJECTS]))
    span = float(max(per.values()) - min(per.values()))
    return dict(
        trend=dict(intercept_mm=float(coef[0]), slope_mm_per_unit=float(coef[1])),
        per_subject_residual_mm=per,
        residual_span_mm=span, within_subject_residual_sd_mm=within_sd,
        cliff=bool(span > within_sd),
        criterion=FROZEN["cliff_criterion"],
        read=("a residual span BELOW the within-subject scatter means the body "
              "costs no more than its queries being off-support — new-user-ness "
              "has dissolved into a task parameter, which is the architecture's "
              "central claim. A span above it is an identity term the frame did "
              "not cancel."))


def step_b(rows) -> dict:
    """Per-subject covariates vs fold performance.  n=5 — DIRECTION ONLY."""
    hh = {s: float(np.median([r["head_height"] for r in rows
                              if r["subject"] == s])) for s in SUBJECTS}
    mean_h = float(np.mean(list(hh.values())))
    covs = dict(
        head_height={s: hh[s] for s in SUBJECTS},
        head_height_deviation={s: abs(hh[s] - mean_h) for s in SUBJECTS},
        own_alpha=dict(OWN_ALPHA),
        preferred_bump_height={s: OWN_ALPHA[s] * hh[s] for s in SUBJECTS},
        commit_height_residual_mm={
            s: (ALPHA_USED[s] - OWN_ALPHA[s]) * hh[s] * 1e3 for s in SUBJECTS},
        mean_fist_travel_mm={s: float(np.mean(
            [r["fist_travel_mm"] for r in rows if r["subject"] == s]))
            for s in SUBJECTS},
    )
    outcomes = dict(
        on_face_pct={s: 100.0 * float(np.mean([r["on_face"] for r in rows
                                               if r["subject"] == s]))
                     for s in SUBJECTS},
        rmse_approach_mm={s: float(np.median([r["rmse_approach_mm"] for r in rows
                                              if r["subject"] == s]))
                          for s in SUBJECTS},
        dsup_median={s: float(np.median([r["dsup_median"] for r in rows
                                         if r["subject"] == s]))
                     for s in SUBJECTS},
        # THE CONTROL. The demonstration is not fitted, so any covariate that
        # orders it is ordering the CORPUS -- commit placement, protocol, the
        # subject's own bump -- and not the estimator. Section 86 established this
        # reading when QC moved the scoring bar; it applies unchanged here.
        demo_on_face_pct={s: 100.0 * float(np.mean(
            [r["demo_margin_mm"] >= 0 for r in rows if r["subject"] == s]))
            for s in SUBJECTS},
        # ... and the model's on-face MINUS the demonstration's, which is the
        # de-tautologised target (section 23 guard 1): what the estimator adds or
        # loses on that body, with the corpus's own difficulty divided out.
        model_minus_demo_pts={s: 100.0 * float(
            np.mean([r["on_face"] for r in rows if r["subject"] == s])
            - np.mean([r["demo_margin_mm"] >= 0 for r in rows
                       if r["subject"] == s])) for s in SUBJECTS},
    )
    tests = {}
    for cn, cv in covs.items():
        x = [cv[s] for s in SUBJECTS]
        for on, ov in outcomes.items():
            rho, p = exact_perm_p(x, [ov[s] for s in SUBJECTS])
            # JACKKNIFE — at n=5 one subject can carry an entire ordering, and
            # D2_05 is on a different commit rule (D2-6), so it is exactly the
            # point most able to manufacture a rank correlation. Dropping each
            # body in turn is the cheapest available check that the direction is
            # not one person. At n=4 the permutation floor is 2/24 = 0.083, so
            # the jackknife reports rho only; NOTHING is testable there.
            jk = {}
            for drop in SUBJECTS:
                keep = [t for t in SUBJECTS if t != drop]
                jk[drop] = round(spearman([cv[t] for t in keep],
                                          [ov[t] for t in keep]), 3)
            tests[f"{cn} -> {on}"] = dict(
                rho=round(rho, 4), exact_p=round(p, 4), n=5,
                jackknife_rho=jk,
                jackknife_span=round(max(jk.values()) - min(jk.values()), 3),
                fragile=bool(np.sign(min(jk.values())) !=
                             np.sign(max(jk.values())) or
                             min(abs(v) for v in jk.values()) < 0.5 * abs(rho)))
    # COVARIATE COLLINEARITY. At n=5 the per-subject covariates are ranks over
    # five points and can be near-identical orderings by accident. If they are,
    # NO test above is identified -- they are all measuring one latent
    # "which body is this" factor, and attributing an effect to head height
    # rather than to preferred bump height is a coin flip. This is the block
    # that decides whether step B has anything in it at all.
    names = list(covs)
    coll = {}
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            coll[f"{a} ~ {b}"] = round(
                spearman([covs[a][s] for s in SUBJECTS],
                         [covs[b][s] for s in SUBJECTS]), 3)
    max_coll = max(abs(v) for v in coll.values())

    return dict(covariates=covs, outcomes=outcomes, tests=tests,
                collinearity=dict(
                    pairs=coll, max_abs=max_coll,
                    identified=bool(max_coll < 0.8),
                    read=("|rho| >= 0.8 between two covariates at n=5 means they "
                          "are the SAME ordering; an effect cannot be attributed "
                          "to one of them. Identification needs bodies that break "
                          "the collinearity, not a better test.")),
                floor=FROZEN["n5_rule"], blocked=FROZEN["blocked"],
                jackknife_rule=("`fragile` = the direction reverses or more than "
                                "halves when ONE body is dropped. A fragile "
                                "ordering at n=5 is one person, not a trend."))


# --------------------------------------------------------------------------
def main() -> int:
    rows = load_takes()
    gate = attach_on_face(rows)
    out = dict(test="body geometry vs a commit-relative model",
               frozen=FROZEN, gate=gate, n_takes=len(rows),
               A1_geometry_to_support=step_a1(rows),
               A2_support_to_error=step_a2(rows),
               A3_identity_cliff=step_a3(rows),
               B_per_subject_n5=step_b(rows))
    Path(OUT).write_text(json.dumps(out, indent=2))

    print(f"reproduction gate: {'PASS' if gate['passed'] else 'FAIL'}")
    for c in gate["checks"]:
        print(f"  {'ok ' if c['ok'] else 'BAD'} {c['arm']:10s} "
              f"shipped={c['shipped']:7.3f} here={c['here']:7.3f}")

    a1 = out["A1_geometry_to_support"]
    print("\nA1  body geometry -> distance-to-support   (n=290 takes)")
    for k, v in a1["per_take"].items():
        print(f"    {k:18s} pooled {v['pooled']:+.3f}   within {v['within']:+.3f}")
    print(f"    per-subject head height vs dsup: linear rho="
          f"{a1['head_height_linear']['rho']:+.3f} "
          f"(exact p={a1['head_height_linear']['exact_p']:.3f}) | "
          f"|deviation| rho={a1['head_height_deviation']['rho']:+.3f} "
          f"(exact p={a1['head_height_deviation']['exact_p']:.3f})")

    a2 = out["A2_support_to_error"]
    print("\nA2  distance-to-support -> error          (within-subject blocked)")
    for k, v in a2["associations"].items():
        print(f"    {k:18s} pooled {v['pooled']:+.3f}   within {v['within']:+.3f}")
    print("    quintile   n   dsup    rmse   on-face%")
    for b in a2["quintiles"]:
        print(f"      {b['quintile']}      {b['n']:3d}  {b['dsup_median']:.4f}  "
              f"{b['rmse_median']:6.2f}  {b['on_face_pct']:6.1f}")

    a3 = out["A3_identity_cliff"]
    print(f"\nA3  identity cliff: residual span {a3['residual_span_mm']:.2f} mm "
          f"vs within-subject sd {a3['within_subject_residual_sd_mm']:.2f} mm "
          f"-> {'CLIFF' if a3['cliff'] else 'NO CLIFF'}")
    for s, v in a3["per_subject_residual_mm"].items():
        print(f"    {s}  {v:+7.2f} mm")

    print("\nB   per-subject covariates (n=5 — DIRECTION ONLY, min p = 0.017)")
    for k, v in sorted(out["B_per_subject_n5"]["tests"].items(),
                       key=lambda kv: kv[1]["exact_p"]):
        flag = " FRAGILE" if v["fragile"] else ""
        print(f"    {k:44s} rho={v['rho']:+.2f}  p={v['exact_p']:.3f}  "
              f"jk[{min(v['jackknife_rho'].values()):+.2f},"
              f"{max(v['jackknife_rho'].values()):+.2f}]{flag}")
    C = out["B_per_subject_n5"]["collinearity"]
    print(f"\n    covariate collinearity: max |rho| = {C['max_abs']:.2f} -> "
          f"{'IDENTIFIED' if C['identified'] else 'NOT IDENTIFIED at n=5'}")
    for k, v in sorted(C["pairs"].items(), key=lambda kv: -abs(kv[1]))[:5]:
        print(f"      {k:56s} {v:+.2f}")
    print(f"\nwrote {OUT}")
    return 0 if gate["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
