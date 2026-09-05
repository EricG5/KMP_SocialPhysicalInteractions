#!/usr/bin/env python3
"""D3 — does a CURRENT-GAP input fix the terminal-velocity/phase fault?

EXPLORATORY, small scope, within-subject, pre-registered here before running.

The idea under test (Eric, 2026-08-26)
--------------------------------------
The shipped input is ``[sep_to_commit, closing_speed]`` and the output is a
correction **relative to the commit**.  Both sides are anchored on the *frozen*
commit, so **nothing in the input says how far the CA still is from the OA
right now**.  The map is a static field: one fist position ⇒ one commanded EE
pose, regardless of where the arm has already got to.  Contacts happen at many
points inside the same small spatial region and *when* they happen is set by the
timing of that particular interaction — so the hypothesis is that the map places
well and phases badly because the phase variable is simply absent from its input.

The proposed fix is one scalar: ``gap(t) = |p_fist(t) − p_ee(t)|``, the current
CA↔OA distance, expressed in the commit frame (a magnitude, so the frame only
matters through the two positions).

⚑ THE TRAP, AND IT DECIDES THE WHOLE EXPERIMENT
-----------------------------------------------
``gap = |sep − corr|`` and ``corr`` **is the output**.  So the new input is a
function of the target.  Train it teacher-forced (the demonstrated EE) and score
it teacher-forced and the model is handed a near-inversion of its own answer:
the number will look spectacular and mean nothing.  **A gap input is a feedback
law, and a feedback law can only be scored in CLOSED LOOP.**

Three arms, therefore:

* **A0 ``[sep, closing]``** — the shipped input.  The baseline.
* **A1 ``[sep, closing, gap]`` TEACHER-FORCED** — gap from the *demonstrated* EE
  at both train and test time.  ⛔ **LEAKAGE DIAGNOSTIC ONLY, never quotable as a
  result.**  It is here for one reason: it is the *upper bound* the closed-loop
  arm is chasing, and if even it does not move ``v_star``, the idea is dead
  without needing a rollout to prove it.
* **A2 ``[sep, closing, gap]`` CLOSED LOOP** — trained identically (behaviour
  cloning off the demonstration), but at test time the gap is recomputed each
  step from the arm's **own previous commanded EE**.  This is the deployable
  form and **it is the only arm that may be quoted.**

Everything else is frozen from the shipped configuration: hyperparameters
(``KMP_KW``), hold subsampling, the §57 closing-speed gate at 0.10 (applied
INSIDE the rollout, because the gated command is what actually feeds back), the
``v_star``/``v_peak`` windows and sign conventions (imported from
``d2_contact_velocity``), and the scoring grids.  Nothing is re-tuned.

Subject choice — and the first thing this probe found
-----------------------------------------------------
The obvious pick was **D3_P2**, the session ``d3_kmp.py`` declared cleanest.  It
is the wrong subject for *this* question and the run proves it: **D3_P2's own
DEMONSTRATION arrives stopped** (``v_star`` −0.004 m/s corpus-wide, +0.012 here,
retreating on 45 % of takes).  There is no terminal velocity in that session to
reproduce, so every arm scores ~0 and the comparison is vacuous.

⚑ **The corpus median demo ``v_star`` of 0.145 m/s hides a per-subject spread
from −0.063 to +0.274** (P5, P4, P2 all ≈ 0 or negative; P8 0.274, P3 0.184,
P7 0.161).  A terminal-velocity experiment run on a subject drawn from the wrong
half of that spread measures nothing — §77's shape again, this time in the
choice of *fold* rather than the choice of null.

So the subject is chosen on **the demonstration's own ``v_star``**, which is a
property of the recorded data and depends on no fit and no arm — choosing on it
is not selecting on the outcome being compared.  Declared: **run on D3_P8 (the
strongest demonstrated closing) and D3_P3 (second), with D3_P2 retained as the
degenerate control that shows what a no-signal session looks like.**
Leave-one-take-out within each subject.

What would count, frozen before the run
---------------------------------------
* **Success** = A2 moves ``v_star`` materially toward the demonstration's
  ``0.145 m/s`` (D3, §5.3) from the shipped ``~0.009`` **while** approach RMSE
  and ``place_mm`` stay within noise of A0.
* **Failure that still teaches** = A1 moves it and A2 does not ⇒ the information
  is real but is not recoverable causally, i.e. the arm cannot estimate its own
  phase from what it can actually see.
* **Dead** = neither moves it ⇒ the phase fault is not an input-observability
  problem, and §96's structural reading stands on D3 too.
* ⚑ Rollout **stability is a reported outcome, not a bug to be tuned away.**
  A feedback law fitted by behaviour cloning can drift off its own training
  distribution; ``max_corr_mm`` and the divergence count are printed.

⛔ This is a within-subject sanity probe on ONE subject.  It cannot establish
cross-user anything and must not be quoted as a corpus result.

Run::

    OMP_NUM_THREADS=1 python3 -m experiments.d3_gap_input
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation as R

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import eval.d1_arrival as A                                          # noqa: E402
import eval.d1_metrics as M                                          # noqa: E402
from experiments.d1_arrival import to_base                           # noqa: E402
from experiments.d1_kmp import SUB, _tgt                             # noqa: E402
from experiments.d2_arrival import sc_index                          # noqa: E402
from experiments.d2_contact_velocity import (                        # noqa: E402
    EDGE_TRIM, QUOTE_W, STALL_EPS, _at, _slope_series,
)
from experiments.d2_deadband import apply_variant                    # noqa: E402
from experiments.d2_kmp import KMP_KW, demo16, in_sep_close          # noqa: E402
from experiments.dataset_d3 import load_d3                           # noqa: E402
from experiments.features_d2 import featurize_take, subsample_hold   # noqa: E402
from kmp_core.reactive import fit_reactive_kmp                       # noqa: E402
from experiments.d3_loso import _ref_builder  # noqa: E402  # §127.12 order-invariant reference builder

OUT = Path("notes/d3/gap_input.json")
SUBJECT = "D3_P8_Session"
GATE_C = 0.10                       # §57, the deployment configuration
DIVERGE_MM = 300.0                  # a commanded correction this large is a runaway

# D3's own measured numbers (notes/d3/contact_velocity_d3.json, `shipped` arm),
# for scale.  The subject here is ONE session, so these are context not a bar.
D3_CORPUS = dict(v_star_demo=0.145, v_star_kmp=0.0086, v_peak_demo=0.2416,
                 v_peak_kmp=0.3525, source="§5.3 / contact_velocity_d3.json")


def in_sep_close_gap(d):
    """``[sep(3); tau*closing(1); gap(1)]`` — row 16 is the current CA↔OA gap."""
    return np.vstack([d[6:9], d[15:16], d[16:17]])


def with_gap(d16: np.ndarray) -> np.ndarray:
    """Append the TEACHER-FORCED gap row: ``|sep − corr|`` from the demo EE."""
    gap = np.linalg.norm(d16[6:9] - d16[0:3], axis=0)[None, :]
    return np.vstack([d16, gap])


def rollout(kmp, S_base: np.ndarray, closing: np.ndarray) -> np.ndarray:
    """Closed-loop prediction.  ``S_base`` = ``[sep(3); tau*closing(1)]``.

    At each step the gap is recomputed from the arm's OWN previous commanded
    correction — never the demonstration's.  The §57 gate is applied *inside*
    the loop because the gated command is what the arm actually executes and
    therefore what feeds back.  The first step's gap uses ``corr = 0``, which is
    exact: the segment starts at commit.
    """
    n = S_base.shape[1]
    armed = np.cumsum(closing > GATE_C) > 0
    out = np.zeros((3, n))
    corr = np.zeros(3)
    for k in range(n):
        gap = float(np.linalg.norm(S_base[:3, k] - corr))
        s = np.concatenate([S_base[:, k], [gap]])
        raw = np.asarray(kmp.predict_mean(s), float)[:3]
        corr = raw if armed[k] else np.zeros(3)
        out[:, k] = corr
    return out


def terminal(P, t_idx, n, t_star) -> dict:
    """``v_star`` / ``v_peak`` / back-off on the demonstrated face normal."""
    P = np.asarray(P, float)
    if P.shape[0] == 3 and P.shape[1] != 3:
        P = P.T
    t, v = _slope_series(P, t_idx, n, QUOTE_W)
    core = v[EDGE_TRIM:-EDGE_TRIM] if v.size > 2 * EDGE_TRIM else v
    z = P @ n
    return dict(v_star=_at(t, v, t_star),
                v_peak=float(np.nanmax(core)) if np.isfinite(core).any() else np.nan,
                backoff_mm=float((z.max() - z[-1]) * 1e3))


def main(subject: str = SUBJECT) -> int:
    SUBJECT = subject
    out_path = OUT.with_name(f"gap_input_{subject[3:5]}.json")
    segs, meta = load_d3(SUBJECT)
    feats = [featurize_take(sg, m) for sg, m in zip(segs, meta)]
    demos_ex = [with_gap(demo16(f)) for f in feats]
    demos_sc = [with_gap(demo16(f, m, contact_inclusive=True))
                for f, m in zip(feats, meta)]
    segs_sc = [A.scoring_seg(sg, m) for sg, m in zip(segs, meta)]
    demos_tr = [d[:, subsample_hold(f)[0]] for f, d in zip(feats, demos_ex)]
    N = len(demos_ex)

    arms = ("demo", "A0 [sep,closing]", "A1 [sep,closing,gap] TEACHER-FORCED",
            "A2 [sep,closing,gap] CLOSED-LOOP", "hold")
    rows = {a: [] for a in arms}

    for i in range(N):
        tr = [demos_tr[j] for j in range(N) if j != i]
        f, m, sc = feats[i], meta[i], segs_sc[i]
        p0, R_base = f["p0"], f["R_base"]

        kmp0, _ = fit_reactive_kmp(tr, in_sep_close, _tgt, **{**KMP_KW, "ref_builder": _ref_builder()})
        kmpG, _ = fit_reactive_kmp(tr, in_sep_close_gap, _tgt, **{**KMP_KW, "ref_builder": _ref_builder()})

        # ---- windowed grid (::SUB) : accuracy ----
        t_w = f["t_rel"][::SUB]
        true_w = demos_ex[i][0:3, ::SUB]
        close_w = f["closing_mps"][::SUB]
        S0_w = in_sep_close(demos_ex[i])[:, ::SUB]
        SG_w = in_sep_close_gap(demos_ex[i])[:, ::SUB]

        pw = {
            "A0 [sep,closing]": apply_variant(
                np.array([kmp0.predict_mean(S0_w[:, k])
                          for k in range(S0_w.shape[1])]).T,
                close_w, "gate", GATE_C),
            "A1 [sep,closing,gap] TEACHER-FORCED": apply_variant(
                np.array([kmpG.predict_mean(SG_w[:, k])
                          for k in range(SG_w.shape[1])]).T,
                close_w, "gate", GATE_C),
            "A2 [sep,closing,gap] CLOSED-LOOP": rollout(kmpG, S0_w, close_w),
            "hold": np.zeros_like(true_w),
        }

        # ---- contact-inclusive grid : terminal velocity + placement ----
        idx = sc_index(len(sc["t"]))
        t_a = np.asarray(sc["t"], float)[idx]
        p_demo = np.asarray(sc["p_ctrl"], float)[idx]
        q_demo = np.asarray(sc["q_ctrl"], float)[idx]
        close_a = np.append(f["closing_mps"], f["closing_mps"][-1])[idx]
        Rc = R.from_quat(q_demo[-1])
        nrm = Rc.as_matrix()[:, 2]              # face normal, toward the human
        t_star = float(t_a[-1])
        S0_a = in_sep_close(demos_sc[i])[:, idx]
        SG_a = in_sep_close_gap(demos_sc[i])[:, idx]

        pa = {
            "A0 [sep,closing]": apply_variant(
                np.array([kmp0.predict_mean(S0_a[:, k])
                          for k in range(S0_a.shape[1])]).T,
                close_a, "gate", GATE_C),
            "A1 [sep,closing,gap] TEACHER-FORCED": apply_variant(
                np.array([kmpG.predict_mean(SG_a[:, k])
                          for k in range(SG_a.shape[1])]).T,
                close_a, "gate", GATE_C),
            "A2 [sep,closing,gap] CLOSED-LOOP": rollout(kmpG, S0_a, close_a),
            "hold": np.zeros((3, len(idx))),
        }

        for a in arms:
            if a == "demo":
                P = p_demo
                sw = dict(rmse_approach_mm=0.0, frac_err_approach=0.0)
                dd = np.zeros(3)
                mx = float(np.linalg.norm(demos_ex[i][0:3], axis=0).max() * 1e3)
            else:
                sw = M.score(pw[a], true_w, t_w)
                P = to_base(pa[a], p0, R_base)
                Pn = np.asarray(P, float)
                if Pn.shape[0] == 3 and Pn.shape[1] != 3:
                    Pn = Pn.T
                dd = Rc.inv().apply(Pn[-1] - p_demo[-1]) * 1e3
                mx = float(np.linalg.norm(pa[a], axis=0).max() * 1e3)
            rec = dict(segment_idx=int(m["segment_idx"]), cell=m["cell"],
                       rmse_approach_mm=sw["rmse_approach_mm"],
                       frac_err=sw.get("frac_err_approach", np.nan),
                       endpoint_mm=float(np.linalg.norm(dd)),
                       place_mm=float(np.hypot(dd[0], dd[1])),
                       along_mm=float(dd[2]), max_corr_mm=mx)
            rec.update(terminal(P, t_a, nrm, t_star))
            rows[a].append(rec)
        print(f"  take {i + 1}/{N} (seg {m['segment_idx']}, cell {m['cell']})",
              flush=True)

    def agg(r):
        vs = np.array([x["v_star"] for x in r], float)
        return dict(
            n=len(r),
            v_star_mps=round(float(np.nanmedian(vs)), 4),
            v_peak_mps=round(float(np.nanmedian([x["v_peak"] for x in r])), 4),
            stalled_pct=round(100 * float(np.mean(np.abs(vs) < STALL_EPS)), 1),
            retreating_pct=round(100 * float(np.mean(vs < -STALL_EPS)), 1),
            backoff_median_mm=round(float(np.nanmedian(
                [x["backoff_mm"] for x in r])), 2),
            rmse_approach_mm=round(float(np.nanmedian(
                [x["rmse_approach_mm"] for x in r])), 2),
            frac_err=round(float(np.nanmedian([x["frac_err"] for x in r])), 3),
            endpoint_mm=round(float(np.nanmedian(
                [x["endpoint_mm"] for x in r])), 2),
            place_mm=round(float(np.nanmedian([x["place_mm"] for x in r])), 2),
            along_mm=round(float(np.nanmedian([x["along_mm"] for x in r])), 2),
            max_corr_mm=round(float(np.nanmax([x["max_corr_mm"] for x in r])), 1),
            diverged_takes=int(sum(x["max_corr_mm"] > DIVERGE_MM for x in r)))

    summary = {a: agg(rows[a]) for a in arms}

    out = dict(
        test="D3 — current CA<->OA gap as a KMP input: does it fix the phase "
             "fault, and does it cost placement?",
        status="EXPLORATORY, within-subject, ONE subject — a foundation probe, "
               "NOT a corpus result",
        subject=SUBJECT, n_takes=N,
        frozen=dict(
            hypothesis="the commit-anchored input carries no state telling the "
                       "arm how close it already is; adding |p_fist - p_ee| "
                       "supplies the missing phase variable",
            leakage_rule="gap = |sep - corr| is a function of the OUTPUT. A1 is "
                         "a LEAKAGE DIAGNOSTIC and an upper bound, never a "
                         "result. Only A2 (closed loop) is quotable.",
            rollout="gap recomputed each step from the arm's OWN previous "
                    "commanded EE; the §57 gate applied INSIDE the loop; first "
                    "step corr=0, exact at commit",
            hyperparameters="unchanged from the shipped fit; nothing re-tuned",
            hold_policy="subsample_hold, frozen D2 policy, training frames only",
            gate=f"§57 closing-speed gate at {GATE_C}",
            v_windows=f"quote {QUOTE_W}s backward-window LSQ slope on the "
                      "demonstrated prop +z at t*; EE-vs-EE so the fixture "
                      "offset cancels (§82)",
            success="A2 moves v_star toward the demo while approach RMSE and "
                    "place_mm hold within noise of A0",
            fold="leave-one-take-out within subject"),
        d3_corpus_reference=D3_CORPUS,
        summary=summary, rows=rows)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(out, indent=1, default=float))

    print(f"\n{SUBJECT} — {N} takes, leave-one-take-out\n")
    hdr = (f"{'arm':38} {'v*':>8} {'v_peak':>8} {'stall%':>7} {'retr%':>7} "
           f"{'RMSE':>7} {'place':>7} {'along':>7} {'|max|':>8}")
    print(hdr)
    for a in arms:
        r = summary[a]
        print(f"{a:38} {r['v_star_mps']:8.4f} {r['v_peak_mps']:8.4f} "
              f"{r['stalled_pct']:6.1f}% {r['retreating_pct']:6.1f}% "
              f"{r['rmse_approach_mm']:7.2f} {r['place_mm']:7.2f} "
              f"{r['along_mm']:7.2f} {r['max_corr_mm']:8.1f}")
    print(f"\nwrote {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1] if len(sys.argv) > 1 else SUBJECT))
