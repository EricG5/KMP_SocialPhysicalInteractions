"""Emit an interactive (drag-to-rotate) view of the D3 commit-frame trajectories.

Companion to :mod:`experiments.d3_trajectory_figure`, which renders the same two
commit-frame panels (C and D) statically.  **Same cut, same frame, same subject
colours**, so the two cannot disagree — this one just turns.

⚠ That was ASPIRATIONAL until 2026-09-06: the static companion never applied the
re-cut, so it drew the retired one.  Fixed there, not here.  If you touch the cut
or the admission pool, change BOTH — the claim above is an invariant to maintain,
not one the code enforces.

Reads ``experiments.dataset_d3.load_corpus``, then filters through
:func:`experiments.d3_admission.sets` — **the single source of truth for who
trains and who is scored** — so what turns on screen is exactly the take set the
models see.  ``--all`` embeds the unfiltered 352 instead.  Writes one
self-contained HTML file that pulls Plotly from cdnjs and carries its data
inline.

Frame (``frames.commitrel.commit_frame_d2``), identical to the static figure::

    origin = achieved commit (FK, settle window)
    +Z     = up_base — verified to be room vertical, corr 1.000000 on all takes
    +X     = horizontal robot→fist bearing AT COMMIT
    +Y     = Z × X

⚑ Start **azimuth** is 0.0° ± 0.1° in this frame BY CONSTRUCTION — +X is defined
as the bearing to the fist.  The panels below cannot show bearing coverage; read
that in the room or derivation frame instead.

Takes are decimated to at most ``MAX_PTS`` samples for the browser.  That is a
display decision only and it is uniform in index, so the hold — roughly half the
segment — keeps roughly half the drawn points, exactly as in the raw stream.

Usage::

    python3 experiments/d3_commit_frame_interactive.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

from experiments.d3_admission import sets as admission_sets
from experiments.d3_contact_cut import recut as _recut
from experiments.dataset_d3 import load_corpus, subjects
from frames.commitrel import commit_frame_d2

OUT = Path("notes/d3/D3_commit_frame.html")
MAX_PTS = 130

# Okabe-Ito, fixed order — the same eight hues as `d3_trajectory_figure.py`, so a
# subject is the same colour in the static figure and in this one.
SUBJ_COLOURS = ["#0072B2", "#D55E00", "#009E73", "#CC79A7",
                "#56B4E9", "#8A6D00", "#7C4DBE", "#333333"]
# Secondary keys get their own ramps; never the subject hues, so a recoloured
# plot can never be mistaken for the subject one.
CUE_COLOURS = {"at_side": "#1f4e79", "hip_front": "#c2410c",
               "forty_five": "#0f766e"}
CELL_COLOURS = {"Z": "#334155", "S": "#1f4e79", "N": "#0f766e",
                "X-lat": "#c2410c", "X-vert": "#a16207", "X-obl": "#9333ea",
                "P": "#be123c", "A": "#64748b"}
SPEED_COLOURS = {"slow": "#0f766e", "natural": "#1f4e79", "fast": "#c2410c"}


def _decimate(P: np.ndarray, n: int = MAX_PTS) -> np.ndarray:
    if P.shape[0] <= n:
        return P
    idx = np.unique(np.linspace(0, P.shape[0] - 1, n).round().astype(int))
    return P[idx]


def collect(admitted_only: bool = True, use_recut: bool = True) -> dict:
    """``use_recut`` applies the FROZEN combined contact cut
    (:mod:`experiments.d3_contact_cut`) before reframing.

    §127: the shipped cut is ``argmin ||p_EE - p_hand||``, which lands at the END
    of the contact dwell -- the marker sits ~64 mm behind the contact face -- so
    34 % of admitted bumps carried >200 ms of POST-CONTACT frames.  Those frames
    are what produced the outward-then-curl CA endpoints visible in the first
    version of this figure, and the negative-x endpoints.  With the re-cut the
    trajectories should end AT contact: no curl, no retreat.

    Admission also moves (+4 takes), so the re-cut view reads
    ``take_qc_recut.json`` -- the pool of record for anything re-cut.
    """
    takes, keep = [], []
    for subject in subjects():
        segs, meta = load_corpus(subs=[subject])
        if use_recut:
            segs, meta = _recut(segs, meta)
        for s, m in zip(segs, meta):
            p0, Rb = commit_frame_d2(m["commit_pos"], m["p_fist_at_commit"],
                                     m["up_base"])
            to_commit = lambda P: (np.asarray(P) - p0) @ Rb * 1e3   # noqa: E731
            oa, ca = _decimate(to_commit(s["p_obs"])), _decimate(to_commit(s["p_ctrl"]))
            takes.append(dict(
                subj=subject.replace("D3_", "").replace("_Session", ""),
                cue=m["hand_start_cue"] or "n/a", cell=m["cell"],
                speed=m["speed_cue"], abort=bool(m["abort_flag"]),
                take=int(m["take_idx"]), seg=int(m["segment_idx"]),
                d=round(float(m["d_realized_mm"])),
                dmag=round(float(m["delta_mag_mm"])),
                ddir=m["delta_dir"] or "none",
                oa=[[round(float(v), 1) for v in p] for p in oa],
                ca=[[round(float(v), 1) for v in p] for p in ca],
            ))
            keep.append(m)
    n_total = len(takes)
    if admitted_only:
        import builtins as _bi, pathlib as _pl
        _ro = _bi.open
        if use_recut and _pl.Path("notes/d3/take_qc_recut.json").exists():
            _bi.open = lambda f, *a, **k: _ro(
                "notes/d3/take_qc_recut.json" if str(f).endswith(
                    "notes/d3/take_qc.json") else f, *a, **k)
        try:
            idx = set(admission_sets(keep)["train"])
        finally:
            _bi.open = _ro
        takes = [t for i, t in enumerate(takes) if i in idx]
    subs = [s.replace("D3_", "").replace("_Session", "") for s in subjects()]
    return dict(
        takes=takes, n_total=n_total, admitted=admitted_only, recut=use_recut,
        colours=dict(
            subj={s: SUBJ_COLOURS[i % len(SUBJ_COLOURS)] for i, s in enumerate(subs)},
            cue=CUE_COLOURS, cell=CELL_COLOURS, speed=SPEED_COLOURS),
        order=dict(subj=subs, cue=list(CUE_COLOURS), cell=list(CELL_COLOURS),
                   speed=list(SPEED_COLOURS)),
    )


HTML = """<title>D3 Commit-Frame Trajectories</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans:wght@400;500;600&display=swap">
<script src="https://cdnjs.cloudflare.com/ajax/libs/plotly.js/3.0.1/plotly.min.js"></script>
<style>
:root {
  --ground:#f4f6f8; --panel:#ffffff; --ink:#14181d; --muted:#5c6b7a;
  --faint:#8493a2; --line:#dce3ea; --line-strong:#c3ceda; --accent:#1f4e79;
  --grid:#e4e9ef; --plot:#ffffff;
}
@media (prefers-color-scheme: dark) {
  :root:not([data-theme="light"]) {
    --ground:#0e1217; --panel:#161c23; --ink:#e7edf3; --muted:#9aa9b8;
    --faint:#71818f; --line:#252d36; --line-strong:#36404b; --accent:#7fb2e0;
    --grid:#242c35; --plot:#161c23;
  }
}
:root[data-theme="dark"] {
  --ground:#0e1217; --panel:#161c23; --ink:#e7edf3; --muted:#9aa9b8;
  --faint:#71818f; --line:#252d36; --line-strong:#36404b; --accent:#7fb2e0;
  --grid:#242c35; --plot:#161c23;
}
* { box-sizing:border-box; }
body {
  margin:0; background:var(--ground); color:var(--ink);
  font-family:"IBM Plex Sans", ui-sans-serif, system-ui, sans-serif;
  font-size:14px; line-height:1.5;
}
.wrap { max-width:1560px; margin:0 auto; padding:22px 24px 30px; }
header { display:flex; flex-wrap:wrap; align-items:baseline; gap:10px 16px;
  padding-bottom:14px; border-bottom:1px solid var(--line-strong); }
h1 { margin:0; font-size:19px; font-weight:600; letter-spacing:-.01em; }
.sub { color:var(--muted); font-size:13px; max-width:74ch; }
.stamp { margin-left:auto; font-family:"IBM Plex Mono", ui-monospace, monospace;
  font-size:11.5px; color:var(--faint); letter-spacing:.02em;
  font-variant-numeric:tabular-nums; }
.rail { display:flex; flex-wrap:wrap; align-items:center; gap:8px 22px;
  padding:12px 0 14px; border-bottom:1px solid var(--line); }
.rail label { display:flex; align-items:center; gap:7px; font-size:12.5px;
  color:var(--muted); }
.eyebrow { font-family:"IBM Plex Mono", ui-monospace, monospace; font-size:10.5px;
  text-transform:uppercase; letter-spacing:.09em; color:var(--faint); }
select, button {
  font:inherit; font-size:12.5px; color:var(--ink); background:var(--panel);
  border:1px solid var(--line-strong); border-radius:4px; padding:4px 8px;
}
button { cursor:pointer; }
button:hover { border-color:var(--accent); color:var(--accent); }
:focus-visible { outline:2px solid var(--accent); outline-offset:2px; }
input[type=checkbox] { accent-color:var(--accent); margin:0; }
.panels { display:grid; grid-template-columns:1fr 1fr; gap:18px; padding-top:18px; }
@media (max-width:1080px) { .panels { grid-template-columns:1fr; } }
.panel { background:var(--panel); border:1px solid var(--line);
  border-radius:6px; padding:14px 14px 8px; }
.panel h2 { margin:0 0 2px; font-size:14.5px; font-weight:600; }
.panel p { margin:0 0 8px; font-size:12.5px; color:var(--muted); }
.plot { width:100%; height:600px; }
footer { margin-top:20px; padding-top:14px; border-top:1px solid var(--line);
  color:var(--muted); font-size:12.5px; display:grid; gap:7px; max-width:96ch; }
footer b { color:var(--ink); font-weight:600; }
code { font-family:"IBM Plex Mono", ui-monospace, monospace; font-size:12px;
  color:var(--ink); }
</style>

<div class="wrap">
<header>
  <h1>D3 commit-frame trajectories</h1>
  <div class="stamp" id="stamp"></div>
  <div class="sub">Drag to rotate, scroll to zoom, right-drag to pan.
  <span id="setline"></span> No model &mdash; the data, not a result.</div>
</header>

<div class="rail">
  <label><span class="eyebrow">Colour by</span>
    <select id="key">
      <option value="subj">subject</option>
      <option value="cue">hand start cue</option>
      <option value="cell">design cell</option>
      <option value="speed">speed cue</option>
    </select></label>
  <label><input type="checkbox" id="aborts" checked> show aborts (cell A, dotted)</label>
  <label><input type="checkbox" id="link" checked> link the two cameras</label>
  <button id="reset">Reset view</button>
  <span class="eyebrow" style="margin-left:auto">click a legend entry to isolate a group</span>
</div>

<div class="panels">
  <section class="panel">
    <h2>Fist &mdash; the model&rsquo;s input space</h2>
    <p>Where the human&rsquo;s fist goes, relative to where the arm is already
       holding. Spread here is coverage; a tube here is not.</p>
    <div class="plot" id="oa"></div>
  </section>
  <section class="panel">
    <h2>End-effector &mdash; the model&rsquo;s output space</h2>
    <p>The correction the KMP has to produce. Note the axis range: this is the
       same frame at roughly a sixth of the scale.</p>
    <div class="plot" id="ca"></div>
  </section>
</div>

<footer>
  <div><b>Frame.</b> Origin = achieved commit from FK. <code>+Z</code> = up,
  verified room vertical (corr 1.000000 across all takes). <code>+X</code> =
  horizontal robot&rarr;fist bearing <em>at commit</em>; <code>+Y</code> =
  Z&nbsp;&times;&nbsp;X. Axes are in millimetres and equal-aspect, so shape is
  not distorted.</div>
  <div><b>Start azimuth is 0.0&deg; &plusmn; 0.1&deg; here by construction</b> &mdash;
  <code>+X</code> <em>is</em> the bearing to the fist. These panels cannot show
  bearing coverage; read that in the room or derivation frame.</div>
  <div><b>Admission.</b> Drawn takes come from <code>d3_admission.sets(meta)</code>
  &mdash; the &sect;86 gate (<code>demo_on_face</code>, <code>no_lunge</code>,
  <code>not_too_late</code>, thresholds frozen from D2), the abort screen, and the
  capture-side defect list. A rejected take is a <em>real take</em>; it is off
  screen because the models are not fitted on it, not because it did not happen.</div>
  <div><b>Segment</b> = <code>commit_event &rarr; contact</code>, contact-exclusive,
  and it <em>includes the hold</em>. Takes are decimated to &le;__MAXPTS__ points for
  the browser &mdash; uniform in index, so the hold keeps its share.</div>
</footer>
</div>

<script>
const DATA = __DATA__;
const T = DATA.takes;
const LBL = {subj:"subject", cue:"start cue", cell:"cell", speed:"speed"};

const css = n => getComputedStyle(document.documentElement).getPropertyValue(n).trim();
const HOME = {eye:{x:1.55, y:-1.65, z:0.85}, up:{x:0, y:0, z:1}};

function traces(field, key, showAborts) {
  const groups = new Map(DATA.order[key].map(g => [g, {x:[], y:[], z:[]}]));
  const dashed = new Map(DATA.order[key].map(g => [g, {x:[], y:[], z:[]}]));
  const ends   = {x:[], y:[], z:[], c:[], t:[]};
  for (const tk of T) {
    if (tk.abort && !showAborts) continue;
    const g = tk[key], bin = (tk.abort ? dashed : groups).get(g);
    if (!bin) continue;
    for (const p of tk[field]) { bin.x.push(p[0]); bin.y.push(p[1]); bin.z.push(p[2]); }
    bin.x.push(null); bin.y.push(null); bin.z.push(null);
    const last = tk[field][tk[field].length - 1];
    ends.x.push(last[0]); ends.y.push(last[1]); ends.z.push(last[2]);
    ends.c.push(DATA.colours[key][g]);
    ends.t.push(`${tk.subj} · take ${tk.take} · cell ${tk.cell}`
      + `<br>${tk.cue} start · ${tk.speed}`
      + `<br>d = ${tk.d} mm · δ = ${tk.dmag} mm ${tk.ddir}`
      + (tk.abort ? "<br><b>abort</b>" : ""));
  }
  const out = [];
  for (const g of DATA.order[key]) {
    const c = DATA.colours[key][g];
    const solid = groups.get(g), dot = dashed.get(g);
    out.push({...solid, type:"scatter3d", mode:"lines", name:g,
      legendgroup:g, hoverinfo:"skip",
      line:{color:c, width:1.6}, opacity:0.42});
    if (dot.x.length) out.push({...dot, type:"scatter3d", mode:"lines",
      name:g, legendgroup:g, showlegend:false, hoverinfo:"skip",
      line:{color:c, width:1.6, dash:"dot"}, opacity:0.34});
  }
  out.push({x:ends.x, y:ends.y, z:ends.z, type:"scatter3d", mode:"markers",
    name:"contact", showlegend:false, text:ends.t, hoverinfo:"text",
    marker:{color:ends.c, size:2.8, opacity:0.95}});
  return out;
}

function layout() {
  const ax = t => ({title:{text:t, font:{size:11}}, color:css("--muted"),
    gridcolor:css("--grid"), zerolinecolor:css("--line-strong"),
    backgroundcolor:css("--plot"), showbackground:true, tickfont:{size:10}});
  return {
    paper_bgcolor:css("--plot"), plot_bgcolor:css("--plot"),
    font:{family:'"IBM Plex Sans", system-ui, sans-serif', color:css("--ink")},
    margin:{l:0, r:0, t:4, b:0}, showlegend:true,
    legend:{orientation:"h", y:-0.02, x:0, font:{size:11},
            bgcolor:"rgba(0,0,0,0)", itemsizing:"constant"},
    scene:{aspectmode:"data", camera:HOME,
      xaxis:ax("+X toward fist (mm)"), yaxis:ax("+Y lateral (mm)"),
      zaxis:ax("+Z up (mm)")},
    hoverlabel:{font:{family:'"IBM Plex Mono", monospace', size:11}},
  };
}

const CFG = {displayModeBar:true, responsive:true, displaylogo:false,
  modeBarButtonsToRemove:["toImage"]};
let syncing = false;

function link(a, b) {
  document.getElementById(a).on("plotly_relayout", ev => {
    if (syncing || !document.getElementById("link").checked) return;
    const cam = ev["scene.camera"];
    if (!cam) return;
    syncing = true;
    Plotly.relayout(b, {"scene.camera": cam}).then(() => { syncing = false; });
  });
}

function draw() {
  const key = document.getElementById("key").value;
  const ab = document.getElementById("aborts").checked;
  Plotly.react("oa", traces("oa", key, ab), layout());
  Plotly.react("ca", traces("ca", key, ab), layout());
}

document.getElementById("stamp").textContent =
  `${T.length}/${DATA.n_total} takes · ${DATA.order.subj.length} subjects · `
  + `${T.filter(t => t.abort).length} aborts`;
document.getElementById("setline").textContent = DATA.admitted
  ? `The ${T.length} ADMITTED takes of ${DATA.n_total} — the set the models are fitted on.`
  : `All ${T.length} takes, no admission filter.`;
document.getElementById("key").onchange = draw;
document.getElementById("aborts").onchange = draw;
document.getElementById("reset").onclick = () => {
  syncing = true;
  Promise.all([Plotly.relayout("oa", {"scene.camera": HOME}),
               Plotly.relayout("ca", {"scene.camera": HOME})])
         .then(() => { syncing = false; });
};
draw();
link("oa", "ca"); link("ca", "oa");
matchMedia("(prefers-color-scheme: dark)").addEventListener("change", draw);
</script>
"""


def main(argv=None) -> int:
    args = argv or sys.argv[1:]
    data = collect(admitted_only="--all" not in args,
                   use_recut="--shipped-cut" not in args)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    html = (HTML.replace("__DATA__", json.dumps(data, separators=(",", ":")))
                .replace("__MAXPTS__", str(MAX_PTS)))
    OUT.write_text(html)
    print(f"wrote {OUT}  ({len(data['takes'])} takes, {OUT.stat().st_size/1e6:.2f} MB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
