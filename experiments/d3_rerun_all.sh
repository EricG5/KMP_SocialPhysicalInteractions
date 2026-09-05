#!/usr/bin/env bash
# D3 FULL RE-RUN — the frozen combined contact cut + the post-arrival-retreat
# gate + the order-invariant reference builder, applied to every D3 artifact.
#
# WHY.  Three changes landed on 2026-09-04 and each moves the admission pool or
# the fit:
#   1. experiments/d3_contact_cut.py  — the shipped cut landed at the END of the
#      contact dwell (34 % of admitted bumps carried >200 ms of post-contact
#      frames, violating D2-9 #11).
#   2. d3_take_qc.py gained `no_post_arrival_retreat` (§127.13) — 5 cell-Z
#      take_idx-44 takes that arrive and then withdraw 29-77 mm.
#   3. Five scripts promoted to `input_sorted_gmr_reference` (§127.12).
# Pool of record: notes/d3/take_qc_recut.json  ->  309/352 admitted, train 288.
#
# RESUMABLE.  A script whose *_recut.json is newer than notes/d3/rerun/.stamp
# is skipped.  Delete the stamp to force everything; delete one artifact to
# force just that one.  Safe to re-run after an interrupt.
#
# USAGE
#   experiments/d3_rerun_all.sh              # 10 slots (dedicated machine)
#   experiments/d3_rerun_all.sh --slots 1    # serial, if the box is in use
#   experiments/d3_rerun_all.sh --dry-run
# Expect ~2.5 h at 10 slots, ~8 h serial.  Peak ~600 MB per worker.
set -uo pipefail
cd "$(dirname "$0")/.."

SLOTS=10; DRY=0
while [ $# -gt 0 ]; do
  case "$1" in
    --slots) SLOTS="$2"; shift 2 ;;
    --dry-run) DRY=1; shift ;;
    *) echo "unknown arg: $1" >&2; exit 2 ;;
  esac
done

LOGDIR=notes/d3/rerun
STAMP=$LOGDIR/.stamp
LOG=$LOGDIR/rerun.log
mkdir -p "$LOGDIR"

# ---- stage 0: the pool of record.  EVERYTHING below depends on it, so it is
# ---- serial and a failure here aborts the run.
echo "=== stage 0: take QC (defines the admission pool) ===" | tee -a "$LOG"
if [ $DRY -eq 0 ]; then
  experiments/run_guarded.sh --mem 4G \
    python3 experiments/d3_recut_rerun.py d3_take_qc > "$LOGDIR/rr_d3_take_qc.log" 2>&1
  rc=$?
  echo "STAGE0 d3_take_qc rc=$rc" | tee -a "$LOG"
  [ $rc -ne 0 ] && { echo "ABORT: pool did not build" | tee -a "$LOG"; exit 1; }
  python3 - <<'PY' | tee -a "$LOG"
import json
s = json.load(open("notes/d3/take_qc_recut.json"))["summary"]
print(f"  pool: admitted {s['n_admitted']}/{s['n_takes']}  "
      f"rejected {s['pct_rejected']} %")
PY
  touch "$STAMP"
fi

# ---- stage 1: everything else.  Longest-first so the tail does not strand.
SCRIPTS="d3_phase_curve d3_ntrain_curve_n8 d3_gap_scale_nested d3_knn_k_sweep
d3_phase_input d3_phase_eval d3_phase_within d3_phase_volume
d3_gap_feedback_robustness d3_gap_scale d3_abort_battery d3_knn_gap
d3_gap_input d3_overshoot_closing d3_person_arrival d3_miss_direction
d3_hold_sweep d3_cross_corpus d3_kmp d3_conj_floor d3_order_dependence
d3_ref_construction d3_endpoint_decomp d3_contact_velocity d3_prop_face
d3_closing_latch d3_face_squareness d3_instrument_check d3_contact_annotation
d3_lowdata_curve d3_lowdata_cell"

run_one() {
  local m="$1" out="notes/d3/${1#d3_}_recut.json"
  if [ -f "$STAMP" ] && [ -f "$out" ] && [ "$out" -nt "$STAMP" ]; then
    echo "SKIP $m (artifact newer than stamp)" >> "$LOG"; return 0
  fi
  local t0=$(date +%s)
  experiments/run_guarded.sh --mem 4G --slots "$SLOTS" \
    python3 experiments/d3_recut_rerun.py "$m" > "$LOGDIR/rr_$m.log" 2>&1
  echo "RERUN $m rc=$? $(( $(date +%s) - t0 ))s" >> "$LOG"
}
export -f run_one; export STAMP LOG LOGDIR SLOTS

echo "=== stage 1: $(echo $SCRIPTS | wc -w) artifacts, $SLOTS slots ===" | tee -a "$LOG"
if [ $DRY -eq 1 ]; then echo "$SCRIPTS" | tr ' ' '\n' | grep . ; exit 0; fi
echo "$SCRIPTS" | tr ' ' '\n' | grep . | xargs -P "$SLOTS" -I{} bash -c 'run_one "$@"' _ {}

# ---- stage 2: the LOSO re-fit.  Its own harness (patches d3_loso_n8) and its
# ---- own 288-value reproduction gate.  Runs LAST so it sees the final pool.
echo "=== stage 2: LOSO re-fit ===" | tee -a "$LOG"
t0=$(date +%s)
experiments/run_guarded.sh --mem 4G --slots "$SLOTS" \
  python3 experiments/d3_loso_recut.py > "$LOGDIR/rr_d3_loso_n8.log" 2>&1
echo "RERUN d3_loso_n8_REFIT rc=$? $(( $(date +%s) - t0 ))s" | tee -a "$LOG"

# ---- stage 2b: artifacts that DEPEND on stage 1 / stage 2 outputs and so
# ---- CANNOT run inside the parallel block (§129.5 / §127.17 ordering hazard).
# ----   d3_terminal_apex     reads contact_velocity_d3_recut.json  (stage 1)
# ----   d3_contact_envelope  reads loso_n8_recut.json              (stage 2)
# ---- ⛔ Run inside stage 1 they would silently read the PREVIOUS run's file.
echo "=== stage 2b: dependent artifacts ===" | tee -a "$LOG"
for m in d3_terminal_apex d3_contact_envelope; do
  t0=$(date +%s)
  experiments/run_guarded.sh --mem 4G --slots "$SLOTS" \
    python3 experiments/d3_recut_rerun.py "$m" > "$LOGDIR/rr_$m.log" 2>&1
  echo "RERUN $m rc=$? $(( $(date +%s) - t0 ))s" | tee -a "$LOG"
done

# ---- stage 3: the figures, from the final pool.
echo "=== stage 3: figures ===" | tee -a "$LOG"
python3 experiments/d3_commit_frame_interactive.py >> "$LOG" 2>&1
python3 experiments/d3_trajectory_figure.py        >> "$LOG" 2>&1

# ---- stage 4: gates.  READ THESE -- a green batch is not a correct batch.
echo "=== stage 4: GATES ===" | tee -a "$LOG"
python3 experiments/d3_rerun_coverage.py 2>&1 | tee -a "$LOG"
echo "COVERAGE rc=$?" | tee -a "$LOG"
python3 experiments/d3_rerun_gates.py 2>&1 | tee -a "$LOG"
echo "DONE $(date -Is)" | tee -a "$LOG"
