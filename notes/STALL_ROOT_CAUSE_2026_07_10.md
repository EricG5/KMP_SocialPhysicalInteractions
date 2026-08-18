# Recording-stall root cause (investigated 2026-07-10)

**TL;DR: the 30–67 ms all-topic recording stalls are generated on the Vicon
PC, inside the UDP sender process. The receiving laptop, the ethernet hop,
the ROS node, and the bag writer are all exonerated. The fix belongs on the
Vicon PC; until it is applied, the recording node now warns the operator in
real time whenever a take is compromised.**

## Evidence chain (all reproducible from the bags + host counters)

1. **Not the network path on the receive side.** The FB_2026_07_10 session
   (10:21–10:25) ran over ethernet (`enp3s0` link up 10:10:32; interface
   counters since the 09:44 boot match the Vicon stream: ~64 k rx packets,
   ~373 B average, near-zero tx). All local drop counters are zero across the
   session: NIC `rx_dropped`/`rx_missed_errors` = 0, UDP
   `RcvbufErrors`/`InErrors` = 0. Whatever was lost never reached this host.
2. **Not marker occlusion / not one topic.** All rigid bodies travel in one
   protobuf datagram per Vicon frame, so a missing datagram gaps all five
   topics together by construction.
3. **The defect is a sender-side "skip to latest".** In moving segments of
   FB_2026_07_10, the message after a 40–55 ms gap is kinematically the
   *adjacent* frame (~1 frame of displacement), followed 1–2 messages later
   by a near-zero-dt message carrying the full accumulated displacement
   (60–90 mm at 1.8 m/s), then normal cadence. Frame-count windows around
   gaps are short by ≈ gap × rate. Together: exactly one buffered/prefetched
   frame survives each stall, the intermediate frames are overwritten at the
   source, then the stream resumes at the live frame. Only an application
   with a 1-deep latest-frame buffer can do this — i.e. the sender's Vicon
   DataStream client loop. A kernel or switch would deliver the backlog late
   (delay), not delete it, and kernel drops would increment RcvbufErrors.
4. **Timeline.** FB_2026_07_07 near-clean (5 gaps); FB_2026_07_08 already
   quasi-periodic (103 gaps, ~2.2 s spacing); FB_2026_07_09 67 gaps ~3.1 s;
   FB_2026_07_10 96 gaps in 233 s at ~2.0 s. Same signature every day
   (including double-gaps 20–40 ms apart), only the period drifts →
   a periodic load appeared on the Vicon PC around 2026-07-08.
5. Clean-take rate is ~236.7–237.1 Hz (measured on gap-free takes), not the
   nominal 240 — the sender is chronically jittery even between stalls.

## What to do on the Vicon PC (the actual fix)

Hunt the ~2 s / 30–60 ms periodic stall on the sender box, in this order:

- **Wi-Fi adapter**: if enabled and *disconnected*, Windows scans every few
  seconds and the driver DPC storm stalls user processes for tens of ms —
  the classic match for this signature. Disable the Wi-Fi adapter entirely.
- **Console window**: never click/select text in the sender's console
  (QuickEdit freezes the process); keep it minimized; remove per-frame
  prints.
- Background load appearing ~Jul 8: updates, Defender scans, browser,
  cloud-sync clients. Close them; try a run with the sender set to
  high/realtime process priority.
- **Sender code (durable fix)**: switch the DataStream client from
  pull-latest/1-frame prefetch to a buffered mode (`ServerPush` with an
  adequate client buffer) or add an app-side queue so every frame is sent
  even if late — the recording node now tolerates late bursts without loss.
  Also populate/keep `MocapData.frame` (it is what the receiver's monitor
  uses to count losses).

## Receiver-side changes applied (ros2_ws/src/data-bridges, 2026-07-10)

Minimal, flagged, no message/topic/QoS changes:

- `vicon_bagger.py`: live stall monitor (node-update checklist #5) — uses the
  protobuf `frame` counter to distinguish **"sender skipped N frames"**
  (unrecoverable; retake if in a contact window) from **"late delivery, no
  loss"**; per-segment summary at recording stop; `stall_warn_gap_sec`
  parameter (default 0.015 in params.yaml).
- `vicon_bagger.py`: the rx loop now drains every queued datagram per
  iteration (was one per loop, which let backlogs drain at only ~arrival
  rate) and requests a 4 MB socket receive buffer. Verified end-to-end with
  a synthetic 240 Hz sender: injected 50 ms delay-bursts land in the bag
  with zero frame loss; injected sender-skips are detected and counted
  exactly.

## Session-day acceptance test (before the next participant)

1. Start bridge + writer with no humans; record ~10 min of the wand or an
   empty-ish volume (any motion fine).
2. `python3 ~/Devel/vicon_data/acceptance_gap_scan.py <bag_dir>` —
   PASS = zero gaps > 15 ms. The scan also prints the residual gap
   distribution and flags the ~2 s periodicity if the sender stall is back.
3. During capture, watch the node log: any `STALL: sender skipped …`
   warning inside a take's contact window → retake immediately (the
   per-segment summary at stop gives the count).
