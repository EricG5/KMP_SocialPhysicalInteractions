"""Commit-relative export of the track-C fist-bump corpus — SIBLING loader.

Frozen spec: ``notes/COMMIT_RELATIVE_PLAN.md``. **Does not modify
``experiments.dataset_fistbump``** — it reuses that module's take iterator, QC,
training cut, origin construction, ``rebase_stream`` and ``rotvec_canonical``,
so every prior track-C number stays reproducible bit-for-bit.

Where ``dataset_fistbump.load_fistbump`` bakes ``interaction_origin`` into its
output, this loader exports the **world-frame** training segment plus the frame
parameters for all three arms, so every arm is a rigid transform of one common
export and no arm can silently differ in its QC, cut or branch handling:

    A  interaction_origin   (observed head, yaw-only, frozen at onset) — control
    W  world                (no anchor at all)                         — control
    K  commit-relative      (CA offer + gravity + CA→OA bearing)       — candidate

Arm A regenerated through this path must equal ``load_fistbump`` to float
precision; that is the Phase-1 parity gate
(``experiments.validate_frames_commitrel``).

Run: ``python3 -m experiments.dataset_fistbump_commitrel`` for a summary.
"""

from __future__ import annotations

import numpy as np

from experiments.dataset_fistbump import interaction_origin, iter_takes
from frames.commitrel import WORLD_FRAME, commit_anchor, commit_frame, assemble12

ARMS = ("A", "W", "K")


def load_commitrel(*, sessions=None, verbose: bool = False,
                   include_reject: bool = False):
    """Load capture sessions → ``(segs, meta)``.

    ``segs``: per-demo dicts of **world-frame** training-cut streams
    ``{p_ctrl, q_ctrl, p_obs, q_obs, t_seg}`` (onset → contact, contact-EXCLUSIVE
    — the identical cut ``load_fistbump`` uses).

    ``meta``: per-demo dicts carrying the frame parameters for every arm
    (``frames["A"|"W"|"K"]`` as ``(p0, R_base)``), the anchor diagnostics from
    the freeze-doc §1 rule, and the existing read-only covariates
    (``head_height_m``, ``launch_dist_m``, ``peak_closure_mps``,
    ``approach_dur_s``, ``q_rel_contact``) so downstream analyses need no second
    pass over the bags.
    """
    segs, meta = [], []
    for item in iter_takes(sessions):
        qc, tk = item["qc"], item["tk"]
        if qc.status == "reject" and not include_reject:
            if verbose:
                print(f"  drop {item['session']} t{item['take']:02d}: "
                      + "; ".join(qc.reject_reasons))
            continue

        t_rel = tk["t"] - tk["t"][0]
        i_on = int(np.searchsorted(t_rel, qc.onset_t))
        i_c = int(np.searchsorted(t_rel, qc.contact_t))
        seg = slice(i_on, i_c)                        # contact-EXCLUSIVE

        # --- the three frames, all frozen at the approach onset ---------------
        p0_a, R_a = interaction_origin(tk["p_hat"][i_on], tk["q_hat"][i_on])
        anchor, a_info = commit_anchor(tk["p_ctrl"], t_rel, i_on)
        p0_k, R_k = commit_frame(anchor, tk["p_obs"][i_on])

        segs.append(dict(
            p_ctrl=tk["p_ctrl"][seg], q_ctrl=tk["q_ctrl"][seg],
            p_obs=tk["p_obs"][seg], q_obs=tk["q_obs"][seg],
            t_seg=t_rel[seg] - t_rel[i_on],
        ))
        meta.append(dict(
            session=item["session"], subject=item["subject"],
            subsession=item["subsession"], take=item["take"],
            tempo=item["tempo"], status=qc.status, T=i_c - i_on,
            onset_t=qc.onset_t, contact_t=qc.contact_t,
            q_rel_contact=qc.q_rel_contact,
            frames={"A": (p0_a, R_a), "W": WORLD_FRAME, "K": (p0_k, R_k)},
            anchor=anchor, anchor_info=a_info,
            # world-frame CA poses at the two ends of the segment — the
            # correction-space geometry (Phase 2) is computed from these
            p_ctrl_onset_world=tk["p_ctrl"][i_on].copy(),
            p_obs_onset_world=tk["p_obs"][i_on].copy(),
            # existing read-only covariates, carried through unchanged
            head_height_m=float(tk["p_hat"][i_on][2]),
            launch_dist_m=float(qc.launch_dist_m),
            peak_closure_mps=float(qc.peak_closure_mps),
            approach_dur_s=float(qc.approach_dur_s),
            p_ctrl_contact_world=(None if qc.p_ctrl_contact is None
                                  else qc.p_ctrl_contact.copy()),
            q_ctrl_contact_world=(None if qc.q_ctrl_contact is None
                                  else qc.q_ctrl_contact.copy()),
            t_seg=t_rel[seg] - t_rel[i_on],
        ))
        if verbose:
            print(f"  keep {item['session']} t{item['take']:02d} [{qc.status}] "
                  f"T={i_c - i_on} anchor_win={a_info['win_s']:.2f}s"
                  + ("  FALLBACK" if a_info["fallback"] else ""))

    if verbose:
        Ts = [m["T"] for m in meta]
        nfb = sum(m["anchor_info"]["fallback"] for m in meta)
        print(f"commit-relative: {len(segs)} segments "
              f"(T median {int(np.median(Ts))}, range {min(Ts)}–{max(Ts)}); "
              f"anchor fallback on {nfb}/{len(meta)}")
    return segs, meta


def demos_in_frame(segs, meta, arm: str):
    """``(12, T)`` demos for one arm — a rigid transform of the common export."""
    if arm not in ARMS:
        raise ValueError(f"unknown arm {arm!r}; expected one of {ARMS}")
    return [assemble12(s, *m["frames"][arm]) for s, m in zip(segs, meta)]


def split_by_subject(demos, meta):
    """``{subject: [demos]}`` — the LOSO fold unit (track-C invariant 9)."""
    out: dict[str, list] = {}
    for d, m in zip(demos, meta):
        out.setdefault(m["subject"], []).append(d)
    return out


def main() -> int:
    segs, meta = load_commitrel(verbose=True)
    print()
    for arm in ARMS:
        demos = demos_in_frame(segs, meta, arm)
        onset = np.array([d[6:9, 0] for d in demos])          # obs fist at onset
        cont = np.array([d[0:3, -1] for d in demos])          # CA at segment end
        print(f"arm {arm}: obs-onset spread (mm about pooled median) "
              f"med {np.median(np.linalg.norm(onset - np.median(onset, 0), axis=1)) * 1e3:6.1f}"
              f" | CA-endpoint spread "
              f"med {np.median(np.linalg.norm(cont - np.median(cont, 0), axis=1)) * 1e3:6.1f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
