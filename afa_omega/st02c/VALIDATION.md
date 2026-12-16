# AFA–Ω ST02-C · Bounded, crash-recoverable HD batches

**Research-only, review-only.** This branch is stacked on [ST02-B Draft PR #8](https://github.com/letsgo0226/UTO-Omega-Film-Studio/pull/8), retaining all preceding PR #1–#8 work and the original ST02-B renderer without modification. This work does **not** produce a completed 30-second HD film, professional artistic approval, or an authenticated certificate. No new GitHub Actions workflow, cloud rendering, schedule, paid service, merge, deployment, release or YouTube upload.

## Engineering model

- `batch.py` calls the unchanged original `st02b/render_hd.py` for **native 1920×1080** source-coordinate drawing. At most **8 frames per manual invocation**, within frame indices 0–359.
- POSIX `flock` nonblocking exclusive lock serializes use of a single output folder. Symlinked output directories, frame files and manifest files are rejected in covered tests.
- PNGs are fully decoded, SHA-256 checked, fsynced, and atomically renamed into place; the manifest is atomically replaced and fsynced **after** the image. An unrecorded PNG after a crash is regenerated rather than trusted.
- A checkpoint is bound to the original renderer's **source bytes SHA-256**, Pillow version, FPS, resolution, and color mode. Changes to these fields cause fail-closed rejection.
- On replay, an intact recorded PNG is verified and skipped. A missing/corrupt recorded PNG is rejected unless the operator explicitly passes `--repair`. The test injection `crash_after_image` is not exposed as a production CLI option.
- An `--audit` command checks recorded frames. The manifest is **not independently authenticated**, does not prevent a malicious actor rewriting both the manifest and files, does not establish immunity to concurrent hostile filesystem mutation, and does not certify subjective artistic quality.

## Manual commands (POSIX + Python 3 + Pillow, no cloud)

From repository root:

```bash
python3 -I afa_omega/st02c/test_batch.py -v
python3 -I afa_omega/st02c/batch.py --out /tmp/afa-st02c --start 0 --count 4
python3 -I afa_omega/st02c/batch.py --out /tmp/afa-st02c --start 4 --count 4
python3 -I afa_omega/st02c/batch.py --out /tmp/afa-st02c --start 0 --count 8
python3 -I afa_omega/st02c/batch.py --out /tmp/afa-st02c --audit
```

A full 360-frame render would require 45 separate calls at the maximum allowed batch size and additional quality/resource reviews. **That full render has not been performed.** The previous 30-second original audio is not changed or re-encoded by ST02-C.

## Actual local reproducibility evidence — 2026-12-16

- **12/12 isolated local tests passed**, including invalid inputs, directory and file symlinks, failed lock acquisition, missing checkpoint, corrupted image and explicit repair, source-fingerprint mismatch, bad JSON manifest, simulated exception between image and checkpoint, and a **real independent child process exited using os._exit(66)** after atomic PNG replacement but before checkpoint commit. A later process regenerated this untracked image successfully.
- First batch frames 0–3: `rendered=4`. Second batch frames 4–7: `rendered=4`. Re-run frames 0–7: `rendered=0, resumed=8`. Audit confirmed **8** recorded PNGs.
- The complete final eight-frame manifest SHA-256: `26d94214b780550cc01974e1b3e6ef49f9d7d63b98ddfe13115b000b15928679`.
- Original ST02-B renderer SHA-256: `5d57e458cd83c9134d1af96dc6c8fb2af39cd61fb2627dbfa36a3cc80705f2ca`; Git Blob SHA-1: `31c295dd95e62361ab3a1ac01422edcee7856b86`.
- `batch.py` local SHA-256: `61e08966a50ee31f0bdf706891b72d7027af3d8fcd11622d3ef3f0a7cbbdb00d`; Git Blob SHA-1: `b05594bed381c82ff2772f6dda06bc3a07f3e39d`.
- `test_batch.py` local SHA-256: `9ed981f0dfb1c70375a28fc910ed4783fcf14c8c6ce44a55dc7add6e10d59fbe`; Git Blob SHA-1: `7b6e6c836767fb3d0bed534d2357ac04974665fe`.

The two new files' Git blob SHA-1 identifiers were independently checked against the local tested files. This verifies identical source bytes, **not GitHub Actions CI**. No Actions run has been initiated for this stage.

## Limitations and next gate

This code has only been exercised in a local POSIX environment. It relies on filesystem atomic rename and fsync semantics and does not demonstrate behavior after power loss, disk corruption or OS reboot. Cross-process cooperation is protected with `flock`, but a hostile actor with write access can still modify files or checkpoints. The source checksum ties outputs to an untrusted local manifest, not an immutable independently attested snapshot.

Next research: independent verifier pinned to a trusted reviewed renderer digest, bounded crash/rollback tests, exact audio-video sync and a complete HD render only after confirmed cost, technical capacity, and external human art review.
