"""Reactive-content audit (CLAUDE.md "Reactive-content audit", 2026-07-22).

The 5-subject / 98-demo corpus was captured with the CONTROLLED agent raising to
a FIXED reference every take and interpersonal standoff CLAMPED (track-C
invariant 7). So the map the KMP fits (observed-fist state -> controlled pose)
carries *reactive* content only if the controlled OUTPUT actually varies with the
observed INPUT across demos. If it does not, a KMP that reaches near-floor error
is a **constant-output regressor in costume** -- it predicts the mean because the
mean IS the answer (the eBIP-handover trap, re-characterisation fact 2). This is
the offline number that quantifies WHY the corpus cannot demonstrate reactivity
and therefore MOTIVATES the observed-agent-leading recapture.

What this measures = the fraction of controlled-side output variance explained by
the observed agent's APPROACH FEATURES, per output dimension, per-person and
pooled. Small => near-constant output => no reactive content to learn.

It does NOT retract the GO verdict: pinning the controlled side is what made the
orientation verdict identifiable (Phase-1->Phase-3 payoff). The audit BOUNDS what
GO covers; it does not overturn it.

--------------------------------------------------------------------------------
FROZEN DEFINITIONS (pre-registered; frozen here BEFORE any number was read, and
logged verbatim into the output JSON so the next capture inherits them exactly).

Everything is derived from the loaded (12,T) origin-frame demos + meta covariates
(experiments.dataset_fistbump); the frozen QC detectors define onset / contact /
launch / peak-closure, so the audit reuses validated definitions rather than
re-deriving them.

REGRESSORS -- observed-agent approach kinematics (7), the reactive SIGNAL a
deployed robot must respond to. Pure observed-side quantities only (the launch
trigger is a coupling quantity, handled in the timing section, NOT a placement
regressor -- keeping placement regressors to observed APPROACH kinematics):
  1-3. obs_start_{x,y,z}  : observed fist position at segment onset, demo[6:9, 0]
                            (origin frame, m) -- "where the reach starts".
  4.   approach_azimuth   : atan2(dy, dx) of displacement d = obs_contact -
                            obs_start (rad) -- horizontal bearing of the reach.
  5.   approach_elevation : atan2(dz, hypot(dx,dy)) of d (rad) -- reach pitch.
  6.   reach_len          : |d| (m) -- how far the observed fist travels.
  7.   peak_closure_mps   : peak observed->controlled closing speed over the
                            approach (QC frozen detector) -- incoming speed.

TARGETS -- controlled-side output:
  PLACEMENT (primary): controlled fist CONTACT POSE.
    - position: demo[0:3, -1]  (origin frame, m) -- the KMP's output endpoint.
    - orientation: demo[3:6, -1] as a rotation, expressed in the tangent space at
      the pooled Karcher mean (3D log-map) so "fraction of variance explained" is
      well defined; for tight clusters the tangent variance ~= mean squared
      geodesic error.
    Reported in the ORIGIN frame (the KMP's output space) AND cross-checked in the
    WORLD frame (fixed reference): if world-frame controlled contact pose is
    near-constant, any origin-frame variance is FRAME-INDUCED (obs-head yaw), not
    behavioural reactivity.
  TIMING (coupling spot-check, reported separately -- different claim):
    - launch_dist_m (QC): inter-fist distance at controlled-fist launch. A TIGHT
      distribution => the controlled agent was distance-keyed in trigger TIMING
      but still stereotyped in PLACEMENT (reactive in *when* it moves, not *where*
      it ends). Report dispersion (per-person + pooled) AND its LOO predictability
      from the observed approach features.
    - approach_dur_s (onset->contact meet duration) as a secondary timing target.

METRICS:
  - Raw output DISPERSION (rms about the mean, mm / deg) reported ALONGSIDE R² so
    "R^2 ~= 0" reads as "there is nothing to explain", not "the fit failed"
    (requested framing). within-person dispersion (same controlled person, fixed
    reference => pure take-to-take + donning noise) is the noise floor; pooled
    dispersion barely above it => no systematic structure at all.
  - R^2 = 1 - SS_res / SS_tot, always LEAVE-ONE-OUT cross-validated (per-person n
    can be ~13 with 7 features -> in-sample R^2 is badly inflated; LOO-CV R^2 goes
    negative when there is no learnable structure, which is the honest signal).
  - Linear OLS (primary, matches the "constant-output" framing) AND a LOO kNN
    local fit (nonlinearity guard: catches coupling the linear model misses).

Run: python3 -m experiments.reactive_content
Outputs: console + notes/fistbump_loso/reactive_content.json + .png
"""

from __future__ import annotations

import json
import os

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.spatial.transform import Rotation as R

from experiments.dataset_fistbump import load_fistbump

OUT_DIR = "/home/eric/Devel/kmp/notes/fistbump_loso"
OUT_JSON = f"{OUT_DIR}/reactive_content.json"
OUT_PNG = f"{OUT_DIR}/reactive_content.png"
KNN_K = 5                    # neighbours for the nonlinearity-guard local fit
OUTLIERS = ("fb0710", "fb0710b")
FEAT_NAMES = ("obs_start_x", "obs_start_y", "obs_start_z",
              "approach_azimuth", "approach_elevation", "reach_len",
              "peak_closure_mps")
C_BLUE, C_AQUA, C_RED, C_GRID = "#2a78d6", "#1baf7a", "#e34948", "#e8e8e4"


# --------------------------------------------------------------- feature/target
def approach_features(d: np.ndarray, m: dict) -> np.ndarray:
    """(7,) frozen observed-approach regressors for one demo (see docstring)."""
    obs = np.asarray(d, float)[6:9]                 # (3,T) observed fist, origin
    start = obs[:, 0]
    disp = obs[:, -1] - start
    dx, dy, dz = disp
    return np.array([
        start[0], start[1], start[2],
        np.arctan2(dy, dx),
        np.arctan2(dz, np.hypot(dx, dy)),
        float(np.linalg.norm(disp)),
        float(m["peak_closure_mps"]),
    ])


def ctrl_contact_pos_origin(d: np.ndarray) -> np.ndarray:
    """Controlled fist contact position, origin frame (KMP output endpoint)."""
    return np.asarray(d, float)[0:3, -1]


def ctrl_contact_rot_origin(d: np.ndarray) -> R:
    return R.from_rotvec(np.asarray(d, float)[3:6, -1])


# --------------------------------------------------------------- stats helpers
def rot_tangent(rots: list, mean: R | None = None):
    """Rotations -> (N,3) log-map tangent coords at their Karcher-ish mean
    (scipy chordal mean). Returns (tangent, mean)."""
    stacked = R.concatenate(rots)
    mean = stacked.mean() if mean is None else mean
    tang = (mean.inv() * stacked).as_rotvec()       # (N,3), small if clustered
    return tang, mean


def rms_disp(Y: np.ndarray) -> float:
    """RMS distance of rows of Y (N,k) about their mean (same units as Y)."""
    c = Y - Y.mean(0)
    return float(np.sqrt(np.mean(np.sum(c ** 2, axis=1))))


def _standardize(X):
    mu, sd = X.mean(0), X.std(0)
    sd = np.where(sd < 1e-12, 1.0, sd)
    return (X - mu) / sd


def loo_r2(X: np.ndarray, Y: np.ndarray, method: str = "ols",
           k: int = KNN_K) -> dict:
    """Leave-one-out CV R^2 of predicting Y (N,k_out) from X (N,p).

    Returns per-output-dim R^2, the variance-weighted aggregate R^2, and the LOO
    RMS residual (same units as Y). R^2 = 1 - SS_res/SS_tot with SS about the
    FULL-sample mean (standard CV convention). Negative => worse than predicting
    the mean == no learnable structure. method: "ols" | "knn"."""
    X = np.asarray(X, float)
    Y = np.asarray(Y, float)
    N = len(Y)
    pred = np.zeros_like(Y)
    for i in range(N):
        tr = np.arange(N) != i
        Xtr, Ytr, xte = X[tr], Y[tr], X[i]
        mu, sd = Xtr.mean(0), Xtr.std(0)
        sd = np.where(sd < 1e-12, 1.0, sd)
        Ztr = (Xtr - mu) / sd
        zte = (xte - mu) / sd
        if method == "ols":
            A = np.hstack([Ztr, np.ones((len(Ztr), 1))])
            beta, *_ = np.linalg.lstsq(A, Ytr, rcond=None)
            pred[i] = np.hstack([zte, 1.0]) @ beta
        else:  # knn, distance-weighted
            dist = np.sqrt(((Ztr - zte) ** 2).sum(1))
            kk = min(k, len(Ztr))
            nn = np.argsort(dist)[:kk]
            w = 1.0 / (dist[nn] + 1e-6)
            pred[i] = (w[:, None] * Ytr[nn]).sum(0) / w.sum()
    ss_res = ((Y - pred) ** 2).sum(0)               # per-dim
    ss_tot = ((Y - Y.mean(0)) ** 2).sum(0)
    with np.errstate(divide="ignore", invalid="ignore"):
        r2_dim = np.where(ss_tot > 0, 1.0 - ss_res / ss_tot, np.nan)
    r2_agg = float(1.0 - ss_res.sum() / ss_tot.sum()) if ss_tot.sum() > 0 else float("nan")
    loo_rms = float(np.sqrt(np.mean(np.sum((Y - pred) ** 2, axis=1))))
    return dict(r2_dim=[round(float(v), 3) for v in r2_dim],
                r2_agg=round(r2_agg, 3), loo_rms=loo_rms)


def within_subject_r2(X: np.ndarray, Y: np.ndarray, subj: np.ndarray,
                      method: str = "ols", k: int = KNN_K,
                      min_n: int = 10) -> dict:
    """Fraction of WITHIN-PERSON output variance explained by the observed
    approach — the confound-clean reactivity number.

    Pooled R^2 is contaminated by between-person structure (per-person donning /
    stance / arm-length): OLS reads it off identity-correlated features and kNN's
    pooled neighbours are mostly same-subject, so both can score high on
    per-person MEANS rather than reactivity. This blocks by subject: within each
    subject (fixed body + donning) LOO-predict Y from X, and score residuals
    against that SUBJECT's mean. R^2 ~ 0 => the controlled output does not track
    the observed approach even for a FIXED person == no reactive content."""
    X, Y = np.asarray(X, float), np.asarray(Y, float)
    ss_res = np.zeros(Y.shape[1])
    ss_tot = np.zeros(Y.shape[1])
    per = {}
    for s in np.unique(subj):
        sel = subj == s
        if sel.sum() < min_n:
            continue
        r = loo_r2(X[sel], Y[sel], method, k)          # scored about subject mean
        Ys = Y[sel]
        sst = ((Ys - Ys.mean(0)) ** 2).sum(0)
        ss_res += sst * (1 - np.array(r["r2_dim"]))     # recover per-subject SS_res
        ss_tot += sst
        per[str(s)] = r["r2_agg"]
    with np.errstate(divide="ignore", invalid="ignore"):
        r2_agg = float(1.0 - ss_res.sum() / ss_tot.sum()) if ss_tot.sum() > 0 else float("nan")
    return dict(r2_agg=round(r2_agg, 3),
                per_subject={s: round(v, 3) for s, v in per.items()})


def dispersion_decomp(Y: np.ndarray, subj: np.ndarray) -> dict:
    """Pooled vs within-person RMS dispersion of Y (N,k). Same controlled person
    every take + fixed reference => within-person dispersion IS the noise floor;
    pooled ~= within => no systematic (incl. reactive) structure above noise."""
    pooled = rms_disp(Y)
    per = []
    for s in np.unique(subj):
        Ys = Y[subj == s]
        if len(Ys) > 1:
            per.append(rms_disp(Ys))
    within = float(np.mean(per)) if per else float("nan")
    return dict(pooled_rms=pooled, within_person_rms=within,
                between_over_pooled=round(
                    float(np.sqrt(max(pooled ** 2 - within ** 2, 0.0)) / pooled)
                    if pooled > 0 else float("nan"), 3))


# --------------------------------------------------------------- main
def main() -> int:
    os.makedirs(OUT_DIR, exist_ok=True)
    demos, meta = load_fistbump()
    subj = np.array([m["subject"] for m in meta])
    subjects = sorted(set(subj))
    print(f"corpus: {len(demos)} demos, {len(subjects)} subjects "
          f"{[f'{s}(n={int((subj==s).sum())})' for s in subjects]}\n")

    X = np.array([approach_features(d, m) for d, m in zip(demos, meta)])   # (N,7)

    # ---- targets ------------------------------------------------------------
    P_orig = np.array([ctrl_contact_pos_origin(d) for d in demos]) * 1e3   # mm
    tang_o, _ = rot_tangent([ctrl_contact_rot_origin(d) for d in demos])
    O_orig = tang_o * (180.0 / np.pi)                                      # deg
    # world-frame cross-check (behaviour actually stereotyped?)
    Pw = np.array([m["p_ctrl_contact_world"] for m in meta]) * 1e3         # mm
    tang_w, _ = rot_tangent([R.from_quat(m["q_ctrl_contact_world"]) for m in meta])
    Ow = tang_w * (180.0 / np.pi)
    dur = np.array([[m["approach_dur_s"]] for m in meta])                  # (N,1) s
    launch = np.array([m["launch_dist_m"] for m in meta]) * 1e3           # mm

    # observed-fist contact position (origin) and the RELATIVE (controlled-minus-
    # observed) contact geometry — the de-tautologised reactive target. When the
    # fists TOUCH they are at the same place, so predicting controlled contact
    # POSITION from the observed approach is near-tautological (the observed
    # features reconstruct where the observed fist went, and the controlled fist
    # is there because they touched). The part of the controlled pose NOT forced
    # by "be where the observed fist is" = its pose RELATIVE to the observed fist
    # at contact (the Variant-B square-to-user offset). Its dispersion + how much
    # the observed approach explains it is the reactive content that a geometric
    # settle-and-drive policy would NOT already give (CLAUDE.md "Making the
    # meeting-point variation the RIGHT variance": endpoint-following != reactive).
    Obs_orig = np.array([np.asarray(d, float)[6:9, -1] for d in demos]) * 1e3  # mm
    Rel_orig = P_orig - Obs_orig                                              # mm
    tang_rel, _ = rot_tangent([R.from_quat(m["q_rel_contact"]) for m in meta])
    Orel = tang_rel * (180.0 / np.pi)                                        # deg

    res = {"n_demos": len(demos), "subjects": subjects, "outliers": list(OUTLIERS),
           "knn_k": KNN_K, "feature_names": list(FEAT_NAMES),
           "frozen_defs": {
               "regressors": "observed approach kinematics (7): obs_start_xyz "
                             "(origin, m), approach_azimuth/elevation (rad), "
                             "reach_len (m), peak_closure_mps (QC)",
               "placement_target": "controlled contact pose: origin-frame "
                             "demo[0:3,-1] pos (mm) + demo[3:6,-1] orient tangent "
                             "(deg) at pooled mean; world cross-check from QC "
                             "contact-frame pose",
               "reactive_content_target": "controlled pose RELATIVE to observed "
                             "fist at contact (ctrl-obs separation, origin, mm + "
                             "q_rel_contact orient tangent, deg) — removes the "
                             "fists-touch endpoint tautology; the reactivity a "
                             "geometric policy would NOT already give",
               "timing_target": "launch_dist_m (QC coupling) + approach_dur_s",
               "r2": "LOO cross-validated, OLS (primary) + kNN (nonlinearity "
                     "guard); dispersion = RMS about mean reported alongside"},
           "placement": {}, "timing": {}}

    # ---- PLACEMENT reactivity ----------------------------------------------
    print("#### PLACEMENT reactivity — controlled CONTACT POSE vs observed approach")
    print("     (dispersion = how much the output even moves; R^2 = LOO-CV frac "
          "explained)\n")

    def report_block(name, Y, unit):
        disp = dispersion_decomp(Y, subj)
        ols = loo_r2(X, Y, "ols")
        knn = loo_r2(X, Y, "knn")
        print(f"  {name}")
        print(f"    dispersion  pooled {disp['pooled_rms']:6.1f}{unit}   "
              f"within-person {disp['within_person_rms']:6.1f}{unit}   "
              f"between/pooled {disp['between_over_pooled']:.2f}")
        print(f"    OLS  LOO-R^2 agg {ols['r2_agg']:+.2f}  per-dim {ols['r2_dim']}"
              f"   LOO-rms {ols['loo_rms']:6.1f}{unit}")
        print(f"    kNN  LOO-R^2 agg {knn['r2_agg']:+.2f}  per-dim {knn['r2_dim']}"
              f"   LOO-rms {knn['loo_rms']:6.1f}{unit}")
        return dict(dispersion=disp, ols=ols, knn=knn, unit=unit.strip())

    res["placement"]["pos_origin_mm"] = report_block(
        "contact POSITION  [origin frame — KMP output space]", P_orig, " mm")
    res["placement"]["orient_origin_deg"] = report_block(
        "contact ORIENTATION [origin frame — KMP output space]", O_orig, " deg")
    print("  -- world-frame cross-check (fixed reference => should be near-"
          "constant; origin variance above this is frame-induced) --")
    res["placement"]["pos_world_mm"] = report_block(
        "contact POSITION  [WORLD frame]", Pw, " mm")
    res["placement"]["orient_world_deg"] = report_block(
        "contact ORIENTATION [WORLD frame]", Ow, " deg")

    # per-person placement R^2 (position, origin) — is there structure within a
    # single body where the frame yaw varies least?
    print("\n  per-person contact-POSITION(origin) LOO-R^2 (OLS):")
    perp = {}
    for s in subjects:
        sel = subj == s
        if sel.sum() >= 10:
            r = loo_r2(X[sel], P_orig[sel], "ols")
            perp[s] = r
            mark = "  <-- OUTLIER" if s in OUTLIERS else ""
            print(f"    {s:9s} n={int(sel.sum()):2d}  LOO-R^2 {r['r2_agg']:+.2f}  "
                  f"LOO-rms {r['loo_rms']:5.1f} mm{mark}")
        else:
            print(f"    {s:9s} n={int(sel.sum()):2d}  (skip, <10 demos)")
    res["placement"]["per_person_pos_origin"] = perp

    # ---- DE-TAUTOLOGISED reactive content (relative contact geometry) --------
    print("\n#### REACTIVE CONTENT — controlled pose RELATIVE to the observed fist")
    print("     (removes the fists-touch tautology; THIS is the reactivity a "
          "geometric\n     settle-and-drive policy would NOT already provide)")
    # how tightly does the controlled contact track the observed contact? (origin)
    ctrl_var = float(np.sum(np.var(P_orig, axis=0)))
    rel_var = float(np.sum(np.var(Rel_orig, axis=0)))
    shared = 1.0 - rel_var / ctrl_var if ctrl_var > 0 else float("nan")
    print(f"  controlled contact tracks observed contact: "
          f"{shared*100:4.0f}% of controlled-contact variance is shared with the "
          f"observed\n     contact location (endpoint/meeting-geometry coupling — "
          f"the tautological part).")
    res["reactive_content"] = dict(
        ctrl_contact_var_mm2=round(ctrl_var, 1), rel_contact_var_mm2=round(rel_var, 1),
        shared_with_obs_contact_frac=round(shared, 3))
    res["reactive_content"]["rel_pos_origin_mm"] = report_block(
        "RELATIVE contact POSITION (ctrl-obs) [square-to-user offset]", Rel_orig, " mm")
    res["reactive_content"]["rel_orient_deg"] = report_block(
        "RELATIVE contact ORIENTATION (q_rel) [square-to-user pose]", Orel, " deg")

    # within-subject reactivity — strips the between-person identity structure
    # (donning / static-C roll bias) that pooled R^2 above still contains
    print("\n  -- WITHIN-SUBJECT reactivity (blocks per-person identity; the "
          "confound-clean\n     reactive number: does the relative pose track "
          "the approach for a FIXED body?) --")
    ws = {}
    for label, Y in (("rel_pos_origin_mm", Rel_orig), ("rel_orient_deg", Orel),
                     ("endpoint_pos_origin_mm", P_orig)):
        wo = within_subject_r2(X, Y, subj, "ols")
        wk = within_subject_r2(X, Y, subj, "knn")
        ws[label] = dict(ols=wo, knn=wk)
        print(f"    {label:24s} OLS within-R^2 {wo['r2_agg']:+.2f}   "
              f"kNN within-R^2 {wk['r2_agg']:+.2f}")
        print(f"      per-subject (OLS): "
              f"{ {s: wo['per_subject'][s] for s in wo['per_subject']} }")
    res["reactive_content"]["within_subject"] = ws

    # ---- TIMING reactivity (coupling spot-check, reported SEPARATELY) --------
    print("\n#### TIMING reactivity — controlled launch trigger (coupling "
          "spot-check)")
    print("     tight launch-distance spread + low R^2 => distance-keyed in "
          "*when*, stereotyped in *where*")
    lp, lw = float(launch.mean()), float(launch.std())
    print(f"  launch_dist  pooled  mean {lp:6.1f} mm  sd {lw:5.1f} mm  "
          f"CV {lw/lp:.2f}")
    per_launch = {}
    for s in subjects:
        v = launch[subj == s]
        per_launch[s] = dict(n=int(len(v)), mean_mm=round(float(v.mean()), 1),
                             sd_mm=round(float(v.std()), 1))
        print(f"    {s:9s} n={len(v):2d}  mean {v.mean():6.1f} mm  sd {v.std():5.1f} mm")
    launch_pred = loo_r2(X, launch[:, None], "ols")
    dur_disp = dispersion_decomp(dur, subj)
    dur_pred = loo_r2(X, dur, "ols")
    print(f"  launch_dist   LOO-R^2 (OLS, from obs approach) {launch_pred['r2_agg']:+.2f}")
    print(f"  meet duration dispersion pooled {dur_disp['pooled_rms']*1e3:5.0f} ms  "
          f"within {dur_disp['within_person_rms']*1e3:5.0f} ms   "
          f"LOO-R^2 {dur_pred['r2_agg']:+.2f}")
    res["timing"] = dict(
        launch_dist_mm=dict(pooled_mean=round(lp, 1), pooled_sd=round(lw, 1),
                            pooled_cv=round(lw / lp, 3), per_person=per_launch,
                            loo_r2_from_approach=launch_pred),
        meet_duration=dict(dispersion_s=dur_disp, loo_r2=dur_pred))

    # ---- verdict (built on the DE-TAUTOLOGISED relative-pose numbers) --------
    # endpoint coupling (tautological) for context only
    ep_r2 = max(res["placement"]["pos_origin_mm"]["ols"]["r2_agg"],
                res["placement"]["pos_origin_mm"]["knn"]["r2_agg"])
    shared = res["reactive_content"]["shared_with_obs_contact_frac"]
    # the reactive read: does the RELATIVE contact pose vary with obs approach,
    # WITHIN a fixed person (identity structure blocked)?
    rp = res["reactive_content"]["rel_pos_origin_mm"]
    ws = res["reactive_content"]["within_subject"]
    rel_pooled_best = max(rp["ols"]["r2_agg"], rp["knn"]["r2_agg"],
                          res["reactive_content"]["rel_orient_deg"]["ols"]["r2_agg"],
                          res["reactive_content"]["rel_orient_deg"]["knn"]["r2_agg"])
    rel_best = max(ws["rel_pos_origin_mm"]["ols"]["r2_agg"],
                   ws["rel_pos_origin_mm"]["knn"]["r2_agg"],
                   ws["rel_orient_deg"]["ols"]["r2_agg"],
                   ws["rel_orient_deg"]["knn"]["r2_agg"])
    rel_disp = rp["dispersion"]["pooled_rms"]
    if rel_best <= 0.10:
        verdict = (
            f"CONSTANT-OUTPUT CONFIRMED. Controlled contact POSITION looks "
            f"predictable (endpoint R^2 {ep_r2:+.2f}) but {shared*100:.0f}% of "
            f"that is the fists-touch tautology (the controlled fist is where the "
            f"observed fist went). Stripping BOTH the tautology and per-person "
            f"identity, the within-subject reactive content — does the "
            f"square-to-user pose track the approach for a FIXED body — is "
            f"ABSENT (best within-R^2 {rel_best:+.2f}; pooled relative R^2 "
            f"{rel_pooled_best:+.2f} was per-person donning, not reactivity; "
            f"relative disp {rel_disp:.0f} mm). The controlled side is "
            f"endpoint-following a stereotyped offset — a geometric "
            f"settle-and-drive policy reproduces it and the reactive KMP is a "
            f"constant-output regressor in costume. Quantitative justification "
            f"for the OA-leading recapture.")
    elif rel_best <= 0.30:
        verdict = (
            f"MOSTLY CONSTANT. Endpoint R^2 {ep_r2:+.2f} is {shared*100:.0f}% "
            f"fists-touch tautology; pooled relative R^2 {rel_pooled_best:+.2f} is "
            f"largely per-person identity. Within a fixed body the square-to-user "
            f"pose carries only WEAK approach-driven structure (within-R^2 "
            f"{rel_best:+.2f}, disp {rel_disp:.0f} mm). Reactivity is thin -> "
            f"OA-leading recapture justified.")
    else:
        verdict = (
            f"WITHIN-SUBJECT REACTIVITY PRESENT (within-R^2 {rel_best:+.2f}, disp "
            f"{rel_disp:.0f} mm) beyond the {shared*100:.0f}% endpoint tautology "
            f"AND beyond per-person identity — re-examine the 'controlled side was "
            f"pinned' premise before writing the corpus off as non-reactive.")
    print(f"\n  endpoint(controlled-position) LOO-R^2 {ep_r2:+.2f} is "
          f"{shared*100:.0f}% shared with the observed contact (tautological)")
    print(f"  pooled relative-pose best LOO-R^2 {rel_pooled_best:+.2f} "
          f"(contaminated by per-person identity)")
    print(f"  WITHIN-SUBJECT relative-pose best R^2 {rel_best:+.2f}  "
          f"(the confound-clean reactive content)")
    print(f"\n  ==> VERDICT: {verdict}")
    res["verdict"] = verdict
    res["endpoint_r2_tautology_note"] = (
        f"endpoint controlled-position R^2={ep_r2:+.2f} is {shared*100:.0f}% "
        f"shared with observed contact location — not reactive content")

    with open(OUT_JSON, "w") as f:
        json.dump(res, f, indent=1)

    # ---- plot ---------------------------------------------------------------
    fig, ax = plt.subplots(1, 3, figsize=(13, 4.2))
    # (a) dispersion: pooled vs within-person for the four pose blocks
    blocks = [("pos\norigin", "pos_origin_mm", "mm"),
              ("pos\nworld", "pos_world_mm", "mm"),
              ("orient\norigin", "orient_origin_deg", "deg"),
              ("orient\nworld", "orient_world_deg", "deg")]
    xs = np.arange(len(blocks))
    w = 0.38
    pooled = [res["placement"][k]["dispersion"]["pooled_rms"] for _, k, _ in blocks]
    within = [res["placement"][k]["dispersion"]["within_person_rms"] for _, k, _ in blocks]
    ax[0].bar(xs - w / 2, pooled, w, color=C_BLUE, label="pooled")
    ax[0].bar(xs + w / 2, within, w, color=C_GRID, label="within-person (noise floor)")
    ax[0].set_xticks(xs); ax[0].set_xticklabels([b[0] for b in blocks], fontsize=8)
    ax[0].set_ylabel("RMS dispersion (mm / deg)")
    ax[0].set_title("output dispersion\n(pooled ~= within => no structure)", fontsize=9)
    ax[0].legend(frameon=False, fontsize=7); ax[0].grid(color=C_GRID, lw=0.7)
    ax[0].set_axisbelow(True)
    # (b) the CONFOUND LADDER — strip tautology then identity; true reactivity
    #     is the last bar (within-subject relative pose)
    ws = res["reactive_content"]["within_subject"]
    ladder = [
        ("endpoint pos\nPOOLED", res["placement"]["pos_origin_mm"]["ols"]["r2_agg"],
         res["placement"]["pos_origin_mm"]["knn"]["r2_agg"], "fists-touch\ntautology"),
        ("endpoint pos\nwithin-subj", ws["endpoint_pos_origin_mm"]["ols"]["r2_agg"],
         ws["endpoint_pos_origin_mm"]["knn"]["r2_agg"], "endpoint-\nfollowing"),
        ("relative pose\nPOOLED", res["reactive_content"]["rel_orient_deg"]["ols"]["r2_agg"],
         res["reactive_content"]["rel_orient_deg"]["knn"]["r2_agg"], "per-person\nidentity"),
        ("relative pose\nwithin-subj", ws["rel_orient_deg"]["ols"]["r2_agg"],
         ws["rel_orient_deg"]["knn"]["r2_agg"], "TRUE\nreactivity"),
    ]
    xt = np.arange(len(ladder))
    ax[1].bar(xt - w / 2, [l[1] for l in ladder], w, color=C_BLUE, label="OLS")
    ax[1].bar(xt + w / 2, [l[2] for l in ladder], w, color=C_AQUA, label="kNN")
    ax[1].axhline(0, color="k", lw=0.8)
    ax[1].axhspan(-0.1, 0.10, color=C_GRID, alpha=0.7, label="|R^2|<=0.10 (no signal)")
    for i, l in enumerate(ladder):
        ax[1].annotate(l[3], (i, 1.0), ha="center", va="top", fontsize=6.5,
                       color="#555")
    ax[1].set_xticks(xt); ax[1].set_xticklabels([l[0] for l in ladder], fontsize=7)
    ax[1].set_ylim(-0.5, 1.05)
    ax[1].set_ylabel("LOO-CV R^2")
    ax[1].set_title("confound ladder\nstrip tautology -> identity -> reactivity", fontsize=9)
    ax[1].legend(frameon=False, fontsize=7, loc="lower left"); ax[1].grid(color=C_GRID, lw=0.7)
    ax[1].set_axisbelow(True)
    # (c) launch distance per person (coupling spot-check)
    for i, s in enumerate(subjects):
        v = launch[subj == s]
        ax[2].scatter([i] * len(v), v, s=14,
                      color=(C_RED if s in OUTLIERS else C_BLUE), alpha=0.6)
        ax[2].scatter([i], [v.mean()], marker="_", s=400, color="k")
    ax[2].set_xticks(range(len(subjects)))
    ax[2].set_xticklabels(subjects, rotation=30, fontsize=8)
    ax[2].set_ylabel("launch inter-fist distance (mm)")
    ax[2].set_title("timing coupling\n(tight => distance-keyed trigger)", fontsize=9)
    ax[2].grid(color=C_GRID, lw=0.7); ax[2].set_axisbelow(True)

    fig.suptitle("fist-bump reactive-content audit — controlled output variance "
                 "explained by observed approach", fontsize=11)
    fig.tight_layout()
    fig.savefig(OUT_PNG, dpi=110)
    plt.close(fig)
    print(f"\n  outputs -> {OUT_JSON}, {OUT_PNG}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
