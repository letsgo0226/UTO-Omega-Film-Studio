# AFA-Ω ST01 exact-source offline validation — 2026-12-14

This report records a **local** reproducibility check for the committed code. It is not a GitHub Actions CI certification, festival-quality assessment, or authorization to deploy.

## Exact code provenance

- GitHub branch: `afa-omega-st01-animatic-offline`, stacked on unmerged ST00 draft PR #4.
- `animatic.py` Git blob SHA-1: `931caa8467352d198c400e762b9845506477d388`; byte-for-byte equal to tested local file (4,594 bytes).
- `test_animatic.py` Git blob SHA-1: `0f614460f748ce552f78d67539ab6dbc52bae0f5`; byte-for-byte equal to tested local file (1,640 bytes).
- Original versions of both files remain in earlier Git commits; fixes remove only a handful of comments/docstring lines to align the checked-in file with the locally tested copies. Artistic output logic is unchanged.

## Local checks actually performed

1. Python isolated invocation: `python3 -I /mnt/data/afa_st01_review/test_animatic.py -v` — **4 tests pass**.
2. Independently regenerate all frames: `python3 -I /mnt/data/afa_st01_review/animatic.py --out /mnt/data/afa_st01_exact_repro --frames 144`.
3. Compare every key/value in the new and prior `manifest.json` `frame_hashes` dictionaries — **all 144 frame SHA-256 digests match**; the shot metadata matches too.
4. New complete manifest SHA-256: `13b033e0536ad5d0375711adee64293ec50c19730af84320d011f8656c0868bf`.
5. Encode with local FFmpeg 7.1.5: `ffmpeg -framerate 12 -i frame_%04d.png -an -c:v libx264 -pix_fmt yuv420p output.mp4`.
6. `ffprobe` confirmed **480×270, 12 fps, 144 frames, 12.000000 seconds**, file size **45,197 bytes**. New local MP4 SHA-256: `a5f84d04b1aa1af521b77d8ce51f365e0f3d7e40b21f978597e52c266d18e066`.

The earlier local preview MP4 had SHA-256 `812ec81cb2f660e455140f3aed9867fff3dfcc2b0f5fb1ba70a0d170e1ba23cb`. Those MP4 files are **not byte-identical**, although the decoded source PNG content hashes match; this is consistent with potentially differing encoding metadata/options. Do not claim the two MP4s have identical bytes.

## Remaining acceptance blockers

- There is **no successful GitHub Actions run** for PR #5.
- No GitHub-hosted film asset or persistent artifact link is verified from this report; local deliverables are not GitHub workflow artifacts.
- Human art-direction and emotional clarity review are required before producing ST02; this is still a low-resolution timed storyboard.
- Preserve all historic commits and safety controls. No merge, paid run, additional schedule, release, YouTube upload, or public film claim was made.
