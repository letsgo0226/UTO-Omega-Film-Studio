# CT-Ω · Custom Time Operator (research prototype, v0.1–v0.3)

This directory preserves the three original Python files from the locally tested CT-Ω v0.3 archive, without rewriting their algorithms. This is a **single-worker, offline research prototype**, not an autonomous film-rendering service.

## Components

- ct_omega.py: an atomic JSON checkpoint for a logical clock (counting distinct caller-accepted task/result pairs), SHA-256 deduplication, monotonic elapsed time and exact frame-to-film-time fractions.
- ct_omega_v2.py: bounded PNG decoding/verification and checkpoint-backed acceptance of unique frame filename/content pairs.
- ct_omega_v3.py: SQLite durable task list, duplicate enqueue rejection, bounded interval between checks, verification of unmodified PNG content, and recovery after closing/reopening the database.

## Local smoke tests

Requires Python 3 and Pillow (PIL). Use a dedicated virtual environment or an existing trusted environment:

    python -m pip install Pillow
    python ct_omega/ct_omega.py
    python ct_omega/ct_omega_v2.py
    python ct_omega/ct_omega_v3.py

These three entry points contain local assertions and print a JSON test report. They were independently re-run locally before import; they have **not yet passed GitHub Actions CI**.

## Meaning and limits

A logical tick represents an accepted unique item; it is not physical time or Blender render progress. v0.3 checks its queue at **bounded, cooperative intervals** (default 1 second between pending items), not a guaranteed 1 Hz hardware timer. A persisted SQLite file survives process restart when retained, but GitHub Actions runners are ephemeral: workflow-to-workflow recovery needs an explicit and independently reviewed persistence design.

- Do not infer that the script renders frames or validates artistic quality.
- SQLite queue is for one worker only; no multi-worker leases, cancellation recovery, or concurrency guarantee.
- Task IDs depend on absolute file paths and content hashes; moving paths can defeat cross-environment deduplication.
- Max runtime checks are cooperative, not a hard subprocess timeout.
- Do not schedule continuous polling to consume runner minutes, circumvent quotas, or incur unapproved cost.
- The original movie rendering PR remains separate. No merge, release, five-minute cron, or seconds-long Actions loop is enabled by this branch.
