# AFA-Ω ST02 · 30-second proof-of-craft study

**Status:** offline, review-only *animated sketch* of **The Tide and the Luminous Seed**. This is **not** award-level quality, native Full HD, or a completed film. The work is stacked on ST01 draft PR #5 (which itself depends on ST00 PR #4); no PR is merged.

## Contents and evidence

- `proof.py` — original 2D procedural artwork (640×360, 12 FPS, 360 frames / 30 seconds), deterministic seeded stars, layered mountains, rising/falling tide, ocean-spirit facial design, seed glow and luminous current; synthesizes a basic original 16 kHz mono WAV tone sequence.
- `test_proof.py` — 3 offline unit tests covering scene/timeline bounds, frame determinism and WAV/sample output.
- `manifest.json` is generated locally and includes SHA-256 hashes of every output PNG and WAV. Not committed, since the output is generated data.

Verified in a local environment with Python 3, Pillow 12.3.0 and FFmpeg; three tests passed. A bounded full run generated 360 PNGs, a 30-second WAV, and a playable 30-second 640×360 H.264/AAC MP4 (443,316 bytes; SHA-256 `d3761687ba7566e361b51d659341e868c0890b601af03f8e9e5848c140b0ac56`). These files were **local artifacts**, not GitHub Actions artifacts. The committed `proof.py` and `test_proof.py` were subsequently checked against the exact tested local file Git blob SHAs.

## Reproduction (manual, offline)

Requires Pillow and FFmpeg already installed locally. Do **not** run recurring cloud jobs.

```sh
python3 -I afa_omega/st02/test_proof.py -v
python3 -I afa_omega/st02/proof.py --out /tmp/afa-st02
ffmpeg -hide_banner -nostdin -y -framerate 12 -i /tmp/afa-st02/frame_%04d.png -i /tmp/afa-st02/score.wav -c:v libx264 -threads 2 -pix_fmt yuv420p -preset veryfast -crf 23 -c:a aac -b:a 96k -t 30 -movflags +faststart /tmp/afa-st02-preview.mp4
ffprobe -v error -show_entries format=duration,size:stream=index,codec_name,width,height,r_frame_rate,nb_frames -of json /tmp/afa-st02-preview.mp4
```

This is a step from the low-resolution four-shot animatic toward an original 30-second timed film sketch, **not** a verified increase in artistic quality, viewer satisfaction or festival competitiveness. The five scenes are descriptive editorial beats, not a scored narrative performance.

## Constraints and next acceptance gates

- Human review of character acting, scene readability, color grading and musical appropriateness before investment in HD/Blender.
- Optional Pillow/FFmpeg platform differences may change encoded PNG/MP4 digests; verify outputs and platform versions. No claim of universal byte-for-byte reproducibility.
- No new GitHub Actions workflow, schedules, remote GPU work, external assets, YouTube upload, festival submission, paid service, or deployment.
- The generated 30-second sound is simple synthesized audio, not professionally mixed film music. Graphics remain stylized proof-of-concept.
- Offline checks test selected invariants, not production readiness or copyright/festival eligibility.
