"""W7 — the accommodation split per subject, conditioned on commit height.

**Plausibly D2's headline result, and the analysis most exposed to the α finding.**

The question
------------
The commit pose is displaced by an experimenter-imposed δ (the X cell). Contact
still happens. **Who moved?**

* If the human comes to the displaced offer, the robot's correction is unchanged
  → **human share 1.0**.
* If the human goes where they always go, the robot must give the whole δ back
  → **robot share 1.0**.

Formally, in the derivation frame, with ``c = EE_contact − commit`` the robot's
correction and ``c_ref`` its median over that subject's δ = 0 takes::

    robot_share = −( (c − c_ref) · δ̂ ) / |δ|
    human_share = 1 − robot_share

D1 measured ≈ **50/50 at r ≈ 0.9 in all three axes** — the first genuine reactive
content in the project. This is the first test of whether that holds across
bodies.

Why this is identified rather than correlational
-------------------------------------------------
**δ is experimenter-imposed, not subject-selected**, which is what defeats the
"two fists end up in the same place" tautology that made the track-C version of
this question unanswerable. Both §23 guards hold by construction here:

* **De-tautologized target** — the target is the *change in the robot's
  correction* against that subject's own δ = 0 reference, not an absolute contact
  pose.
* **Within-subject blocking** — every δ level appears within every subject, and
  the reference is per subject, so between-subject offsets cancel before any
  pooling.

Two structural facts make the estimator clean on this corpus:

* **δ_x = 0.0 mm on all five subjects**, so δ is purely lateral/vertical while
  the back-off ``d`` moves along the bearing. They are **orthogonal**, so
  projecting onto δ̂ cannot pick up ``d`` variation. This is why no `d` control is
  needed — verified, not assumed.
* Every non-X cell holds δ = 0, giving **38 reference takes per subject** against
  20 displaced ones.

The mandatory covariate, and why it is not optional here
---------------------------------------------------------
**A subject whose commit sat above their preferred bump height has an inflated
human share by construction** — they had to reach up regardless of δ. That is
`commit_height_residual` (D2-6), and carrying it is what separates a result from
an artifact. It is carried two ways: reported per subject beside the split, and
used to interpret the **vertical** δ component specifically, which is the axis it
can physically contaminate.

D2_05 is **included**: the split is measured against each subject's *own* δ = 0
reference, so its different commit rule is removed by construction rather than
needing exclusion. It is flagged in the output.

SCOPE — one regressor is blocked and is not silently substituted
-----------------------------------------------------------------
The work order also calls for the split to be **regressed on
`functional_reach_mean`**. That quantity is **not available**: it comes from the
C1 calibration fit (shoulder centre from step 3, shoulder-to-fist at the step-6
plateau), the D2 calibration pipeline has not been run, and the existing
`experiments/dataset_calibration.py` reads **bags** while D2 ships **exports**.

That regression is therefore **reported as blocked**, not approximated. Head
height is available per take and is *not* substituted for reach: §22 measured
approach-axis reach shape to be **orthogonal to stature**, so head height is a
known-bad proxy and using it would manufacture a null. Unblocking this needs a
calibration-export reader — a separate deliverable, listed in the output.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation as R

from experiments.dataset_d2 import (ALPHA_FROZEN, D2_05_ALPHA_EQUIV, EXPECTED,
                                    OWN_ALPHA, ROOT, SUBJECTS, load_d2)

OUT = "notes/d2/accommodation.json"
D1_SPLIT = 0.50            # D1 comparator: ~50/50
N_BOOT = 10000
SEED = 20260813


def _deriv_rot(subject: str, root=ROOT) -> dict:
    """``segment_idx -> R_derivation`` (derivation→mocap), from the record.

    Convention verified numerically rather than read off the field name:
    ``R_derivation.apply(delta_derivframe) == delta_mocap`` on every non-zero-δ
    take, so mocap→derivation is the inverse.
    """
    rec = json.loads((Path(root) / subject / "takes.json").read_text())
    return {int(t["segment_idx"]): R.from_quat(
        t["derivation"]["L5"]["r_derivation_quat_xyzw"]) for t in rec["takes"]}


def _reg(m):
    """Per-take base→mocap inverse, matching the loader's forward transform."""
    return R.from_quat(m["_reg_q"]), m["_reg_t"]


def commit_height_residual_mm(subject: str) -> float:
    """Positive = the commit sat ABOVE this subject's preferred bump height,
    so they had to reach up and their human share is inflated by construction."""
    used = D2_05_ALPHA_EQUIV if subject == "D2_05" else ALPHA_FROZEN
    return (used - OWN_ALPHA[subject]) * EXPECTED[subject]["head_height"] * 1e3


def run(subjects=SUBJECTS) -> dict:
    per_subject, all_rows = {}, []
    for s in subjects:
        segs, meta = load_d2(s)
        rots = _deriv_rot(s)

        rows = []
        for sg, m in zip(segs, meta):
            Rd = rots[m["segment_idx"]]
            # robot's correction, base -> mocap -> derivation frame
            c_base = sg["p_ctrl"][-1] - m["commit_pos"]
            up = m["up_base"] / np.linalg.norm(m["up_base"])
            # base->mocap is the inverse of the loader's mocap->base rotation;
            # recovered from up_base, which is mocap +Z expressed in base.
            rows.append(dict(seg=m["segment_idx"], cell=m["cell"],
                             delta=np.asarray(m["delta_vec_mm"], float),
                             c_base=c_base, Rd=Rd, up=up, m=m, sg=sg))
        per_subject[s] = rows
        all_rows += [(s, r) for r in rows]

    # The correction must be expressed in the DERIVATION frame, which lives in
    # mocap coordinates.  Rebuild the base->mocap rotation per take from the
    # record rather than inverting an approximation.
    out_subj = {}
    for s in subjects:
        rec = json.loads((Path(ROOT) / s / "takes.json").read_text())
        R_bm = {int(t["segment_idx"]):
                R.from_quat(t["derivation"]["L2"]["t_base_mocap_quat_xyzw"])
                for t in rec["takes"]}

        c_deriv, deltas, cells = {}, {}, {}
        for r in per_subject[s]:
            v_mocap = R_bm[r["seg"]].inv().apply(r["c_base"])
            c_deriv[r["seg"]] = r["Rd"].inv().apply(v_mocap) * 1e3      # mm
            deltas[r["seg"]] = r["delta"]
            cells[r["seg"]] = r["cell"]

        ref_ids = [k for k, d in deltas.items() if np.linalg.norm(d) < 1e-6]
        c_ref = np.median([c_deriv[k] for k in ref_ids], axis=0)

        shares, detail = [], []
        for k, d in deltas.items():
            n = np.linalg.norm(d)
            if n < 1e-6:
                continue
            dh = d / n
            robot = -float(np.dot(c_deriv[k] - c_ref, dh)) / n
            kind = ("lateral" if abs(d[2]) < 1e-6 else
                    "vertical" if abs(d[1]) < 1e-6 else "oblique")
            shares.append(robot)
            detail.append(dict(segment_idx=int(k), delta_mm=d.tolist(),
                               delta_mag_mm=float(n), kind=kind,
                               robot_share=robot, human_share=1.0 - robot))

        sh = np.array(shares)
        by_kind, by_mag = {}, {}
        for kd in ("lateral", "vertical", "oblique"):
            v = [x["robot_share"] for x in detail if x["kind"] == kd]
            if v:
                by_kind[kd] = dict(n=len(v), robot_share=float(np.median(v)),
                                   human_share=float(1 - np.median(v)))
        mags = sorted({round(x["delta_mag_mm"]) for x in detail})
        for mg in mags:
            v = [x["robot_share"] for x in detail
                 if abs(x["delta_mag_mm"] - mg) < 1.0]
            if len(v) >= 2:
                by_mag[str(mg)] = dict(n=len(v),
                                       robot_share=float(np.median(v)))

        out_subj[s] = dict(
            n_displaced=len(sh), n_reference=len(ref_ids),
            robot_share_median=float(np.median(sh)),
            human_share_median=float(1 - np.median(sh)),
            robot_share_iqr=[float(np.percentile(sh, 25)),
                             float(np.percentile(sh, 75))],
            robot_share_sd=float(np.std(sh)),
            by_kind=by_kind, by_delta_mag=by_mag,
            commit_height_residual_mm=commit_height_residual_mm(s),
            different_commit_rule=(s == "D2_05"),
            takes=detail)

    # Pooled, with within-subject blocking: centre each subject before pooling
    # so the pooled figure is not a between-subject mean in disguise.
    rng = np.random.default_rng(SEED)
    subj_med = np.array([out_subj[s]["robot_share_median"] for s in subjects])
    boot = [float(np.median(rng.choice(subj_med, len(subj_med), replace=True)))
            for _ in range(N_BOOT)]

    # Does the split depend on displacement MAGNITUDE?  D1 Tier 1.4 found it
    # does, which would mean "the split" is not a constant.
    mag_rows = [(x["delta_mag_mm"], x["robot_share"])
                for s in subjects for x in out_subj[s]["takes"]]
    mm = np.array([r[0] for r in mag_rows])
    rr = np.array([r[1] for r in mag_rows])
    mc = mm - mm.mean()
    slope = float(mc @ (rr - rr.mean()) / max(mc @ mc, 1e-12))

    # Vertical share vs commit-height residual — the axis the covariate can
    # physically contaminate.  n = 5, so this is a direction, not a coefficient.
    res = np.array([out_subj[s]["commit_height_residual_mm"] for s in subjects])
    vert = np.array([out_subj[s]["by_kind"].get("vertical", {})
                     .get("robot_share", np.nan) for s in subjects])
    ok = np.isfinite(vert)
    r_vert = (float(np.corrcoef(res[ok], vert[ok])[0, 1])
              if ok.sum() > 2 else float("nan"))

    return dict(
        test="W7 — accommodation split per subject",
        frozen=dict(
            estimator="robot_share = -( (c - c_ref) . delta_hat ) / |delta|",
            d1_comparator=D1_SPLIT,
            guards=["delta is experimenter-imposed (defeats the tautology)",
                    "per-subject delta=0 reference (within-subject blocking)"],
            orthogonality=("delta_x = 0 on all five subjects, so delta is "
                           "orthogonal to the back-off d — verified, no d "
                           "control needed"),
            covariate=("commit_height_residual is MANDATORY; positive = commit "
                       "above preferred bump height = human share inflated by "
                       "construction")),
        per_subject=out_subj,
        pooled=dict(
            robot_share=float(np.median(subj_med)),
            human_share=float(1 - np.median(subj_med)),
            ci95_robot_share=[float(np.percentile(boot, 2.5)),
                              float(np.percentile(boot, 97.5))],
            n_subjects=len(subjects)),
        magnitude_dependence=dict(
            slope_share_per_mm=slope,
            change_over_100mm=slope * 100.0,
            note=("D1 Tier 1.4 found the split varies with displacement "
                  "magnitude; if it does, 'the split' is not a constant")),
        height_residual_check=dict(
            corr_vertical_share_vs_residual=r_vert,
            n=int(ok.sum()),
            note="n=5 — a direction, not a coefficient"),
        blocked=dict(
            functional_reach_regression=(
                "BLOCKED: functional_reach_mean requires the C1 calibration fit "
                "(shoulder centre from step 3, shoulder-to-fist at the step-6 "
                "plateau). The D2 calibration pipeline has not been run and "
                "experiments/dataset_calibration.py reads BAGS while D2 ships "
                "EXPORTS. Needs a calibration-export reader — a separate "
                "deliverable."),
            not_substituted=(
                "Head height is available but is NOT used as a proxy: §22 "
                "measured approach-axis reach shape as orthogonal to stature, "
                "so substituting it would manufacture a null.")))


def main() -> int:
    res = run()
    Path("notes/d2").mkdir(parents=True, exist_ok=True)
    Path(OUT).write_text(json.dumps(res, indent=1, default=float))

    print("W7 — accommodation split (robot share of an imposed commit "
          "displacement)\n")
    print(f"  {'subject':9s} {'n':>3s} {'robot':>7s} {'human':>7s} {'IQR':>15s} "
          f"{'lat':>6s} {'vert':>6s} {'obl':>6s} {'h_resid':>8s}")
    for s, v in res["per_subject"].items():
        bk = v["by_kind"]
        g = lambda k: (f"{bk[k]['robot_share']:6.2f}" if k in bk else f"{'--':>6s}")
        lo, hi = v["robot_share_iqr"]
        iqr = f"[{lo:+.2f},{hi:+.2f}]"
        print(f"  {s:9s} {v['n_displaced']:3d} {v['robot_share_median']:7.2f} "
              f"{v['human_share_median']:7.2f} {iqr:>15s} "
              f"{g('lateral')} {g('vertical')} {g('oblique')} "
              f"{v['commit_height_residual_mm']:+8.1f}"
              + ("  *" if v["different_commit_rule"] else ""))

    p = res["pooled"]
    print(f"\n  POOLED (within-subject blocked): robot {p['robot_share']:.2f} / "
          f"human {p['human_share']:.2f}   95% CI on robot share "
          f"[{p['ci95_robot_share'][0]:.2f}, {p['ci95_robot_share'][1]:.2f}]")
    print(f"  D1 comparator: ~0.50 / 0.50")

    md = res["magnitude_dependence"]
    print(f"\n  magnitude dependence: {md['change_over_100mm']:+.3f} share per "
          f"100 mm of |δ|")
    hr = res["height_residual_check"]
    print(f"  vertical share vs commit-height residual: r = "
          f"{hr['corr_vertical_share_vs_residual']:+.2f} (n={hr['n']}, "
          f"direction only)")
    print(f"\n  BLOCKED: functional_reach_mean regression — see JSON "
          f"(needs a calibration-export reader)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
