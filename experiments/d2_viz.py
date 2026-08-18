"""Entry point for the D2 response figures (``notes/VISUALIZATION_PLAN.md``).

Reads the **gated** Stage-0 artifact (:mod:`experiments.d2_predictions`) and
draws it.  Fits nothing, scores nothing, writes no JSON — the figures are
diagnostics and produce no rows in any table.

Run::

    python3 -m experiments.d2_viz --take D2_03:12
    python3 -m experiments.d2_viz --examples          # one per §79 class
    python3 -m experiments.d2_viz --check             # gate only
    python3 -m experiments.d2_viz --group delta       # the lateral δ ladder
    python3 -m experiments.d2_viz --group all         # every grouping, both views
    python3 -m experiments.d2_viz --conventions       # Stage-3 gate figure
    python3 -m experiments.d2_viz --means delta       # per-level median + IQR
    python3 -m experiments.d2_viz --play D2_03:12     # interactive playback
    python3 -m experiments.d2_viz --save-play D2_03:12 --fmt gif

Groupings: ``delta`` (the lateral ladder — the corpus's coverage instrument),
``d`` (back-off, cell N), ``standoff`` (cell P), ``speed`` (cells S+H),
``subject`` (the LOSO folds), ``hesitation`` (cell H).  Views: ``paths`` (EE
correction paths in the commit frame) and ``contact`` (the §79 contact plane).
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np

from viz import data as D
from viz import figures as F
from viz import style
from viz.groups import GROUPINGS

OUTDIR = Path("notes/d2/figures")


def render(t: D.Take, which: str, tag: str = "") -> Path:
    fig = F.single_pair(t, which=which)
    OUTDIR.mkdir(parents=True, exist_ok=True)
    name = (f"{tag + '_' if tag else ''}{t.subject}_seg{t.seg:02d}"
            f"_{t.rec['cell']}.png")
    p = OUTDIR / name
    fig.savefig(p)
    fig.clf()
    print(f"  wrote {p}")
    return p


def render_group(kind: str, view: str, arms, which: str,
                 plane: str | None = None) -> Path:
    from viz import groups as G
    fig = F.grouped(kind, arms=arms, view=view, plane=plane, which=which)
    OUTDIR.mkdir(parents=True, exist_ok=True)
    p = OUTDIR / f"group_{kind}_{view}.png"
    fig.savefig(p)
    fig.clf()
    groups, _ = G.GROUPINGS[kind]()
    print(f"  wrote {p}\n     {G.level_report(groups)}")
    return p


def check() -> bool:
    """Stage-1 gate — the figures' geometry must reproduce the scored scalars.

    Stage 0 proved the *artifact* reproduces the frozen tables.  This proves the
    **rendering layer's own reconstruction** — its axes, its fixture correction,
    its gap — reproduces the per-take scalars those tables aggregate.  Without
    it a figure can be drawn on a wrong axis and still look entirely reasonable,
    which is the failure mode this project keeps finding.
    """
    takes = D.load_all()
    bad = []
    for t in takes:
        for k, v in t.check().items():
            if not all(x for x in v.values() if isinstance(x, bool)):
                bad.append((t.name, k, v))
    print(f"\nStage-1 gate — geometry vs scored scalars, {len(takes)} takes "
          f"x {len(D.manifest()['arms'])} arms x 2 axes")
    print(f"  perpendicular miss + along-axis shortfall + min-gap + "
          f"never-arrives: {len(bad)} disagreement(s)")

    # The classification the figures headline with must match the corpus totals
    # published in §79 — the same check, at take level rather than aggregate.
    import json
    ca = json.loads(Path("notes/d2/contact_alignment.json").read_text())
    ok = not bad
    print(f"\n  §79 classification, recomputed per take vs "
          f"notes/d2/contact_alignment.json:")
    for arm, ref in (("kmp_gated", "kmp gated"), ("dist", "dist"),
                     ("demo", "demo")):
        for which in ("Y", "horiz"):
            got = [F.classify(t, arm, which) for t in takes]
            e = ca["results"][which]["arms"][ref]
            pairs = (("contact", "contact_pct"), ("temporal", "temporal_pct"),
                     ("spatial", "spatial_pct"))
            row, bad_row = [], False
            for kind, key in pairs:
                g = 100 * got.count(kind) / len(got)
                bad_row |= abs(g - e[key]) > 1e-6
                row.append(f"{kind} {g:5.1f}/{e[key]:5.1f}")
            ok &= not bad_row
            print(f"    {arm:11s} axis {which:5s} " + "  ".join(row)
                  + ("" if not bad_row else "   <-- MISMATCH"))

    if bad:
        for n, k, v in bad[:5]:
            print(f"    MISMATCH {n} {k}: {v}")
    print(f"\n  GATE {'PASSED' if ok else 'FAILED'}"
          + ("" if ok else " — do not read these figures."))
    return ok


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--take", help="SUBJECT:SEGMENT, e.g. D2_03:12")
    ap.add_argument("--examples", action="store_true",
                    help="render one representative take per §79 class")
    ap.add_argument("--check", action="store_true", help="run the gate only")
    ap.add_argument("--axis", default="Y", choices=("Y", "horiz"),
                    help="decomposition axis: base +Y (primary) or robot→fist")
    ap.add_argument("--group", help="grouping: "
                    + "|".join(sorted(GROUPINGS)) + ", or 'all'")
    ap.add_argument("--view", default="both",
                    choices=("paths", "contact", "both"),
                    help="grouped view: correction paths or the §79 contact plane")
    ap.add_argument("--plane", choices=("xy", "xz", "yz"),
                    help="path plane; default xy for --group delta, else xz")
    ap.add_argument("--play", help="SUBJECT:SEGMENT — interactive playback")
    ap.add_argument("--save-play", help="SUBJECT:SEGMENT — export playback; "
                                        "use --fmt gif|html")
    ap.add_argument("--take3d", help="SUBJECT:SEGMENT — static 3-D scene: the "
                                     "CA and OA trajectories in one commit frame")
    ap.add_argument("--play3d", help="SUBJECT:SEGMENT — rotatable 3-D playback "
                                     "at the interaction's own speed")
    ap.add_argument("--save-play3d", help="SUBJECT:SEGMENT — export the 3-D "
                                          "playback (camera orbits; a file "
                                          "cannot be dragged)")
    ap.add_argument("--speed", type=float, default=1.0,
                    help="playback rate multiplier; 1.0 = REAL TIME (default)")
    ap.add_argument("--full", action="store_true",
                    help="play the whole segment including the CA hold "
                         "(default trims to just before OA onset)")
    ap.add_argument("--rock", type=float, default=18.0,
                    help="degrees the camera rocks either side of the start "
                         "angle on a 3-D export (a file cannot be dragged); "
                         "0 pins the camera")
    ap.add_argument("--save", action="store_true",
                    help="write --take3d to a PNG instead of opening a window "
                         "(a saved 3-D view is one fixed projection)")
    ap.add_argument("--elev", type=float, default=None, help="3-D elevation")
    ap.add_argument("--azim", type=float, default=None, help="3-D azimuth")
    ap.add_argument("--arms", help="comma-separated arms for the 3-D views "
                                   "(default demo,kmp_gated)")
    ap.add_argument("--fmt", default="gif", choices=("gif", "html"),
                    help="playback export format (no MP4: ffmpeg is not "
                         "installed here)")
    ap.add_argument("--conventions", action="store_true",
                    help="the Stage-3 gate: three alignment conventions "
                         "side by side on one stratum")
    ap.add_argument("--means", help="per-level median+IQR for a grouping, "
                                    "or 'all'")
    ap.add_argument("--conv", default="sep", choices=("sep", "launch",
                                                      "duration"),
                    help="alignment convention for --means (default: the "
                         "PRIMARY separation-indexed one)")
    args = ap.parse_args()

    style.apply()
    if args.check:
        return 0 if check() else 1

    if not check():
        print("\nRefusing to render from an artifact that fails the gate.")
        return 1

    if args.take3d or args.play3d or args.save_play3d:
        from viz import three_d as T3
        spec = args.take3d or args.play3d or args.save_play3d
        sub, seg = spec.split(":")
        take = D.get(sub, int(seg))
        arms = (tuple(a.strip() for a in args.arms.split(","))
                if args.arms else T3.SCENE_ARMS)
        cam = dict(elev=args.elev if args.elev is not None else T3.ELEV,
                   azim=args.azim if args.azim is not None else T3.AZIM)
        OUTDIR.mkdir(parents=True, exist_ok=True)
        stem = f"{take.subject}_seg{take.seg:02d}_{take.rec['cell']}"
        if args.take3d:
            # A window by default.  A saved 3-D PNG is ONE fixed projection,
            # which is the exact ambiguity this view exists to remove — so the
            # file is opt-in, not the default.
            if args.save:
                fig = T3.figure_3d(take, arms=arms, which=args.axis, **cam)
                p = OUTDIR / f"scene3d_{stem}.png"
                fig.savefig(p)
                fig.clf()
                print(f"\n  wrote {p}   (one fixed projection — use "
                      f"--take3d without --save to rotate it)")
            else:
                print(f"\n  opening 3-D scene for {take.name} — DRAG either "
                      f"box to rotate (both cameras stay linked)")
                T3.show_scene(take, arms=arms, which=args.axis, **cam)
        elif args.play3d:
            print(f"\n  opening rotatable 3-D playback for {take.name} "
                  f"at {args.speed:g}x — DRAG to rotate")
            T3.show(take, arms=arms, which=args.axis, speed=args.speed,
                    full=args.full, **cam)
        else:
            p = OUTDIR / f"play3d_{stem}.{args.fmt}"
            T3.save(take, p, arms=arms, which=args.axis, speed=args.speed,
                    full=args.full, rock=args.rock, **cam)
            print(f"\n  wrote {p}")
        return 0

    if args.play or args.save_play:
        from viz import playback as PB
        spec = args.play or args.save_play
        sub, seg = spec.split(":")
        take = D.get(sub, int(seg))
        if args.play:
            print(f"\n  opening interactive playback for {take.name}")
            PB.show(take)
        else:
            OUTDIR.mkdir(parents=True, exist_ok=True)
            p = OUTDIR / (f"play_{take.subject}_seg{take.seg:02d}"
                          f"_{take.rec['cell']}.{args.fmt}")
            PB.save(take, p)
            print(f"\n  wrote {p}")
        return 0

    if args.conventions:
        fig = F.conventions()
        OUTDIR.mkdir(parents=True, exist_ok=True)
        p = OUTDIR / "mean_conventions.png"
        fig.savefig(p)
        fig.clf()
        print(f"\n  wrote {p}")
        return 0

    if args.means:
        kinds = sorted(GROUPINGS) if args.means == "all" else [args.means]
        OUTDIR.mkdir(parents=True, exist_ok=True)
        print()
        for k in kinds:
            fig = F.mean_grouped(k, conv=args.conv)
            p = OUTDIR / f"mean_{k}_{args.conv}.png"
            fig.savefig(p)
            fig.clf()
            print(f"  wrote {p}")
        return 0

    if args.group:
        kinds = sorted(GROUPINGS) if args.group == "all" else [args.group]
        views = (("paths", "contact") if args.view == "both"
                 else (args.view,))
        print()
        for k in kinds:
            for v in views:
                render_group(k, v, ("demo", "kmp_gated"), args.axis,
                             args.plane)
        return 0

    if args.take:
        s, seg = args.take.split(":")
        render(D.get(s, int(seg)), args.axis)
    if args.examples or not args.take:
        print("\nrendering one representative take per §79 class "
              "(median perpendicular error within the class):")
        for kind, t in F.pick_examples(which=args.axis).items():
            render(t, args.axis, tag=kind)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
