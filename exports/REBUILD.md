# Rebuilding `exports/`

The model artifacts in this folder are gitignored and rebuilt from the D3 corpus. Only
the hand-written docs are tracked: this file, `SHIP_THIS.md`, both `HANDOFF.md` and both
`preflight/README.md`.

> ⛔ **Rebuild ONLY through `experiments/d3_recut_rerun.py`.** Run directly
> (`python3 -m experiments.d3_export_knn`, …) the scripts load the **retired** contact
> cut. Nothing errors, and every artifact comes out wrong: the k-NN store has
> **65 339 frames / 289 takes** instead of **52 669 / 288** (§137.1).

## Prerequisites

- `data/D3_corpus_20260825/` at the repo root.
- Python 3 with numpy and scipy. Verified with **numpy 1.26.3, scipy 1.15.3**; the
  byte-identical result below is only established for those versions.

## 1. Build

From the repo root, in this order (later steps read earlier output):

```bash
G=experiments/run_guarded.sh
R=experiments/d3_recut_rerun.py
$G python3 $R d3_export_model --folds    # KMP: deployment model + 8 LOSO fold stores
$G python3 $R d3_export_knn --gate       # k-NN store + round-trip gate; writes knn_runtime/README.md
$G python3 $R d3_export_replay           # KMP replay fixtures (built from the fold stores)
$G python3 $R d3_export_replay_knn       # k-NN replay fixtures
$G python3 $R d3_preflight_pack          # hardware checks 1-2, KMP arm
$G python3 $R d3_preflight_pack_knn      # hardware checks 1-2, k-NN arm
```

About 4.5 minutes in total. `run_guarded.sh` pins BLAS to one thread and caps memory:
two unpinned runs hard-froze the machine on 2026-09-04.

## 2. Copy what no script writes

```bash
mkdir -p exports/knn_runtime/node && cp kmp_runtime/*.py exports/knn_runtime/node/
for t in kmp_runtime knn_runtime; do
  mkdir -p exports/$t/docs
  cp notes/HARDWARE_CHECKS_FIRST_HOUR.md notes/LIVE_TRIAL_PROTOCOL.md \
     notes/ONLINE_DEV_SETUP_20260906.md notes/d3/D3_RESULTS_RECUT.md exports/$t/docs/
done
```

`knn_runtime/node/` is the predict-only runtime package (`kmp_runtime/`) shipped beside
the store. The 2026-09-06 `docs/` carried an older `D3_RESULTS_RECUT.md`, from before
§138 was added; the tracked one is newer.

## 3. Check the result

```bash
python3 - <<'EOF'
import json
k = json.load(open("exports/knn_runtime/knn_d3_deployment.json"))
m = json.load(open("exports/kmp_runtime/kmp_d3_deployment.json"))
assert (k["n_stored_frames"], k["n_train_takes"]) == (52669, 288), "k-NN store is on the wrong cut"
assert k["npz_sha256"] == "e08dd6b3bd22b053d0e070be59d353e343d85e9fd8fa00a3c58a21b61bf65e00", k["npz_sha256"]
assert m["npz_sha256"] == "b3715e62680eaf2978f6e50372552f5f621ee2e105a4532424958a4d3f590768", m["npz_sha256"]
print("OK: matches the trees certified on 2026-09-06")
EOF
```

**Verified 2026-12-18** from commit `9846e1d`: all 72 `.npz`/`.json` artifacts in the
two trees are identical in content to the 2026-09-06 trees, and both deployment `.npz`
files are byte-identical. The only field that differs is `source_git_sha` in each JSON,
which records the commit that built it. `knn_runtime/README.md` also comes out identical.

## 4. Re-certify before shipping

The deployment gates must be re-run whenever a store is rebuilt:

```bash
$G python3 $R d3_pipeline_gate         # KMP: check 0, streaming/state gate
$G python3 $R d3_knn_pipeline_gate     # k-NN: G0-G5
```

These were not re-run in the 2026-12-18 verification. The rebuilt artifacts are
byte-identical to the ones gated on 2026-09-06 (gate table in `SHIP_THIS.md`).

## Not rebuilt

`_backup_retired_cut/` holds quarantined retired-cut output and is intentionally not
reproduced.
