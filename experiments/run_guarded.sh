#!/usr/bin/env bash
# Run a long analysis so that it CANNOT take the machine down.
#
# WHY THIS EXISTS.  On 2026-09-04 two full LOSO runs were launched in parallel
# with unpinned BLAS.  The laptop hard-froze: the journal stops mid-line with no
# OOM kill and no panic, i.e. it never got to flush.  This box is 16 cores /
# 14 GB RAM / 2 GB swap on a *realtime* kernel, and `d2_ntrain_curve.py:65-71`
# already records the mechanism -- "a LOSO fold is ~40 s single-threaded and
# ~36 s on 16 threads (sys time ~= user time -- the runtime is thrashing, not
# computing)".  Two unpinned processes is up to 32 spinning BLAS threads on 16
# cores plus two copies of the corpus resident.
#
# Four guards, each closing one part of that:
#   1. BLAS pinned to ONE thread per process, exported before python starts.
#   2. A cgroup memory ceiling, so an overrun kills the JOB, not the machine.
#   3. An exclusive lock: a second guarded job refuses to start.
#   4. nice/ionice, so the desktop stays usable while it runs.
#
# DEDICATED-MACHINE MODE (added 2026-09-04, after Eric moved to a desktop and
# freed this laptop for evaluation runs).  `--slots N` replaces guard 3's
# exclusive lock with an N-slot semaphore, so N jobs may run at once.  Guard 1
# is UNCHANGED and is why this is safe: every worker still gets ONE BLAS thread,
# so N workers use N cores rather than N*16 spinning threads.  More threads per
# fit buys nothing here (see the thrashing measurement above); the headroom is
# concurrency ACROSS jobs.  Budget memory as N * observed-RSS (~600 MB for
# LOSO-class jobs), NOT as N * --mem: the ceiling is per-job and only kills an
# offender.
#
# Usage:  experiments/run_guarded.sh [--mem 8G] [--slots N] <command...>
set -euo pipefail

MEM=8G
SLOTS=1
while true; do
  case "${1:-}" in
    --mem)   MEM="$2";   shift 2 ;;
    --slots) SLOTS="$2"; shift 2 ;;
    *) break ;;
  esac
done
[ $# -ge 1 ] || { echo "usage: $0 [--mem 8G] [--slots N] <command...>" >&2; exit 2; }

if [ "$SLOTS" -le 1 ]; then
  LOCK=/tmp/kmp-guarded-analysis.lock
  exec 9>"$LOCK"
  if ! flock -n 9; then
    echo "REFUSED: another guarded analysis is already running (lock $LOCK)." >&2
    echo "These jobs are serialised on purpose -- running two in parallel is what" >&2
    echo "froze the machine on 2026-09-04.  Wait for it, or kill it deliberately." >&2
    exit 3
  fi
  echo "[guard] exclusive lock held"
else
  # N-slot semaphore: block until one of SLOTS lock files is free.  Blocking
  # (not -n) is deliberate -- a driver can queue more jobs than slots and they
  # drain in order instead of failing.
  SLOTDIR=/tmp/kmp-guard-slots; mkdir -p "$SLOTDIR"
  GOT=0
  while [ $GOT -eq 0 ]; do
    for i in $(seq 1 "$SLOTS"); do
      exec 9>"$SLOTDIR/$i.lock"
      if flock -n 9; then GOT=$i; break; fi
    done
    [ $GOT -eq 0 ] && sleep 2
  done
  echo "[guard] slot $GOT of $SLOTS"
fi

export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
       NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1

TIMEF=/tmp/kmp-guard-time.$$.txt
trap 'rm -f "$TIMEF"' EXIT
echo "[guard] mem ceiling $MEM, swap off, BLAS=1 thread, nice 10"
echo "[guard] free before: $(free -m | awk '/^Mem:/{print $7" MB available"}')"
START=$(date +%s)

set +e
systemd-run --user --scope --quiet \
  -p "MemoryMax=$MEM" -p "MemorySwapMax=0" -p "CPUWeight=20" \
  nice -n 10 ionice -c3 /usr/bin/time -v -o "$TIMEF" "$@"
RC=$?
set -e

if [ -f "$TIMEF" ]; then
  grep -E "Maximum resident set size|Elapsed \(wall" "$TIMEF" \
    | sed "s/^[[:space:]]*/[guard] /"
fi
echo "[guard] free after: $(free -m | awk '/^Mem:/{print $7" MB available"}')"
echo "[guard] exit $RC after $(( $(date +%s) - START ))s"
if [ $RC -eq 137 ] || [ $RC -eq 9 ]; then
  echo "[guard] KILLED at the $MEM ceiling -- the job was too big, the machine is fine." >&2
  echo "[guard] Re-run with a higher --mem only if the box can spare it." >&2
fi
exit $RC
