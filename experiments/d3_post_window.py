#!/usr/bin/env python3
"""Extended-window reader: commit → NEXT commit, for the abort safety probe.

⚑ WHY IT EXISTS.  ``load_d3`` cuts the segment **contact-exclusive** (D2-2), and
for an abort "contact" is the fist's closest approach — the moment the human
turns away.  **So the withdrawal is not in `segs` at all**: every abort's
`p_ctrl` stops exactly where the interesting behaviour begins.  The data IS in
the export (`contact.post_contact_s` ≈ 9.4–100 s), so this reads
``[t_commit, t_window_end)`` straight from the npz, using the same registration,
body filter and ordering as the loader.

⛔ **SCORING ONLY.**  D2-2's *never train on post-contact* is unchanged and
absolute — the retreat is operator-driven backdrive and DMP-owned at deployment.
Nothing here may enter a training pool.

⚠ It is a SIBLING of ``dataset_d3.py``, not an edit to it: that loader carries
the corpus gate, and widening its window would change what the gate asserts.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation as R

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from experiments.dataset_d3 import (ROOT, _npz, _registration)      # noqa: E402


def extended_segs(subject: str, cells=("A",), root=ROOT) -> tuple[list, list]:
    """``(segs, meta_keys)`` over ``[t_commit, t_window_end)`` for chosen cells.

    Each seg carries the same field names ``featurize_take`` consumes, so the
    commit-frame featurizer runs on it unmodified.
    """
    root = Path(root)
    rec = json.loads((root / subject / "takes.json").read_text())
    mo, ee = _npz(root / subject / "mocap.npz"), _npz(root / subject / "robot_ee.npz")
    m_body, m_seg = mo["body"], mo["segment_idx"]
    m_ta, m_tn = mo["t_aligned"], mo["t_native"]
    m_P = np.stack([mo["x"], mo["y"], mo["z"]], 1)
    e_seg, e_ta = ee["segment_idx"], ee["t_aligned"]
    e_P = np.stack([ee["x"], ee["y"], ee["z"]], 1)
    e_Q = np.stack([ee["qx"], ee["qy"], ee["qz"], ee["qw"]], 1)

    segs, keys = [], []
    for take in rec["takes"]:
        lab = take["label"]
        if cells is not None and lab["cell"] not in cells:
            continue
        si = int(take["segment_idx"])
        t0 = float(take["t_commit"])
        tc = float(take["contact"]["t"])
        tw = take.get("t_window_end")
        # null on the last take of a session — bound by the stream's own end
        tw = float(tw) if tw is not None else float(m_ta[m_seg == si].max())
        R_bm, t_bm = _registration(take)

        h = (m_seg == si) & (m_body == "Observed_Hand") & (m_ta >= t0) & (m_ta < tw)
        i_h = np.where(h)[0]
        i_h = i_h[np.argsort(m_ta[i_h])]
        t_ta, t_tn = m_ta[i_h], m_tn[i_h]
        p_obs = R_bm.apply(m_P[i_h]) + t_bm

        w = (e_seg == si) & (e_ta >= t0) & (e_ta < tw)
        i_e = np.where(w)[0]
        i_e = i_e[np.argsort(e_ta[i_e])]
        # nearest-time pairing of the 1 kHz EE onto the 240 Hz fist clock
        j = np.searchsorted(e_ta[i_e], t_ta).clip(0, i_e.size - 1)
        sel = i_e[j]

        segs.append(dict(t=t_ta, t_aligned=t_ta, t_native=t_tn, t_rel=t_ta - t0,
                         p_obs=p_obs, q_obs=np.zeros((len(i_h), 4)),
                         p_ctrl=e_P[sel], q_ctrl=e_Q[sel],
                         # index of the abort instant on this extended grid
                         k_abort=int(np.searchsorted(t_ta, tc).clip(0, len(t_ta) - 1)),
                         t_abort=tc, t_window_end=tw))
        keys.append((subject, si))
    return segs, keys


def main() -> int:
    tot = 0
    for s in json.loads((Path(ROOT) / "corpus_index.json").read_text())["subjects_exported"]:
        segs, keys = extended_segs(s)
        for sg, k in zip(segs, keys):
            n, ka = len(sg["t"]), sg["k_abort"]
            tot += 1
            if k[1] in (segs and keys[0][1],):
                pass
        d = [len(sg["t"]) - sg["k_abort"] for sg in segs]
        post_s = [(sg["t"][-1] - sg["t_abort"]) for sg in segs]
        print(f"{s[3:5]}  {len(segs)} aborts   frames after the abort: "
              f"{min(d)}–{max(d)}   seconds: {min(post_s):.1f}–{max(post_s):.1f}")
    print(f"\n{tot} abort takes carry a post-abort window")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
