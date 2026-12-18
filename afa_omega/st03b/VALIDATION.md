# AFA–Ω ST03-B: five-shot 24 FPS character-acting animatic

**Date:** 2026-12-18. **Research-only Draft PR**, stacked on ST03-00 Draft PR #12. This work produces a genuine new local 30-second animated 2D storyboard with an original minimalist synthesized score. It does **not** replace the earlier ST02-E native-1080p deliverable: ST03-B is deliberately a **960×540 / 24 FPS direct-drawn animatic**, prioritizing differentiated shot design and key acting over pixel resolution.

## Directorial structure

The story retains the original five intervals in `st03/shot_plan.json`, now implemented as five *visibly different* compositions:

| New shot | Time | Visible change |
|---|---|---|
| 1. Ebb | 00:00–00:06 | Shore-wide view; falling waterline; spirit changes from playful to worried. |
| 2. Discovery | 00:06–00:12 | Low close-up of stranded seed and cracked sand; spirit is small in background. |
| 3. Hesitation | 00:12–00:18 | Character close-up, troubled expression, recoil, pause and return toward seed. |
| 4. Gift | 00:18–00:24 | Medium exchange composition; the creature's energy diminishes as finite sparkling water travels toward seed. |
| 5. Open hope | 00:24–00:30 | New quiet dawn-wide frame; tired spirit rests, seed sprouts without guaranteed universal happy ending. |

The soundtrack is newly synthesized from the original project's narrative cue design, with one note family and deliberate amplitude shift per six-second beat. It is **not** professional composition, mixing or expressive foley. There are no outside copyright-encumbered characters, sampled music, downloaded textures, paid AI generations, YouTube uploads or festival submissions.

## Exact local production verification

The actual local research environment was Python 3.13.5, Pillow 12.3.0, NumPy 2.3.5, FFmpeg 7.1.5. A real output exists, with these checks:

- **720/720 unique ordered PNG files**, with per-image SHA-256 verified against the manifest and PNG decoder-confirmed geometry/mode.
- **30.000000 second MP4**, H.264 960×540, **24/1 fps**, **720 frames**, one AAC 16kHz audio stream, 752,097 bytes.
- Full FFmpeg video **and** audio decoding succeeded, and `verify.py` independently accepted the video, 720 PNGs, WAV, and source pin.
- WAV: 480,000 mono 16-bit PCM samples at 16 kHz (30 seconds).
- **12/12 local unit tests passed** after fixes, including timeline bounds, distinct compositions, deterministic rendering/audio, visual story transitions, manifest checks and the blocked release flag.
- This is **local** reproducibility evidence, **not** GitHub Actions CI or independently commissioned artistic evaluation.

| Item | SHA-256 |
|---|---|
| `animatic.py` exact tested file | `0ef1475d9c9383f0b5c5b4982067ea292a0f406f134fb437268bfaf4bec7cece` |
| `test_animatic.py` exact tested file | `7ba4f05ed42ba34617567669cc0f2814758e3cda40de0bf002bf42bf894a2448` |
| `verify.py` exact tested file | `2137af76ccc693dbdce9066f4721dd234e7792af3124533c2cc1104f608c863f` |
| `manifest.json` for 720 frames | `97ea332a23596b966b15fc583deb8cef5302caa93ba46c7aff9d54777a409e4a` |
| Original synthesized `score.wav` | `ab5ebd5214ed47382fa00b7358bb4de2c9a1f6c9d4912c4d2a6764591d412d2c` |
| **ST03-B final playable MP4** | **`22733191c5b0caa6d259dbbb753ed5d959d82379fb2549e86c6a0073b22fcd59`** |

Git blob SHA-1 independently matched the tested local source:
- `animatic.py`: `d496ca2bc677c203bcf86b779be8ea6409151800`
- `test_animatic.py`: `f30c6005aaf27e66741fb1e2336bf76f6c42f3b6`
- `verify.py`: `04f955f33d274e7ec5a929a4f5bd1764f076ea9a`

## Manual reproduction and validation

From the repository root, using locally available Python, NumPy, Pillow and FFmpeg (no GitHub Actions):

```sh
python3 -I afa_omega/st03b/test_animatic.py -v
python3 -I afa_omega/st03b/animatic.py --out /tmp/afa-st03b
ffmpeg -hide_banner -nostdin -loglevel error -y -framerate 24 \
  -i /tmp/afa-st03b/frame_%04d.png -i /tmp/afa-st03b/score.wav \
  -map 0:v:0 -map 1:a:0 -c:v libx264 -preset veryfast -crf 20 \
  -threads:v 2 -pix_fmt yuv420p -r 24 -frames:v 720 \
  -c:a aac -b:a 96k -movflags +faststart /tmp/afa-st03b.mp4
python3 -I afa_omega/st03b/verify.py \
  --frames /tmp/afa-st03b --source afa_omega/st03b/animatic.py \
  --video /tmp/afa-st03b.mp4 --full-decode
```

A fresh complete frame render can take substantial local CPU time. FFmpeg output metadata and bytes may vary with platforms and encoder versions; per-frame checksum comparison only refers to the validated reference environment. The verifier validates a **self-declared** manifest plus separately pinned source bytes; this is **not** a signed third-party certificate or protection from an authorized malicious actor.

## Full failure history retained

1. Initial isolated unit-test invocation failed due to test import path omission; test now inserts its own directory into `sys.path`.
2. An early test checked a non-informative pixel outside the expressive character and failed; it was replaced with a meaningful tide-recession color comparison rather than falsely reported as a pass.
3. The first complete render attempt failed when a new seed sprout's tiny leaf bounding box had its right edge smaller than the left. The generator was corrected to draw leaves only after sprout growth exceeds 0.18; associated unit tests passed.
4. A subsequent full-render attempt exceeded the local tool invocation time allowance after about 706 PNG frames; the partial series was not called a film. The 14 missing/incomplete frames (indices 706–719) were rendered with the **same corrected generator**, followed by a fresh 720-frame manifest, full image integrity audit and full MP4 decode. No paid cloud action was used.

These failures are engineering records, not evidence of major infrastructure or film-release readiness.

## Next review gate

Present the new animatic to at least two humans with **no plot explanation**, note whether they understand the seed's danger, the creature's hesitation and the cost of helping, and record objections. Then separately review expression, animation polish, richer sound design, lighting, authorship/rights and festival eligibility. Full-HD or higher-resolution ST03 production should follow those gates, not precede them.

The existing ST02-E 1080p study and all earlier PRs are retained. **No merge, CI run, automated schedule, cloud render, fee, deployment, release or YouTube upload. `release_ready=false` remains in force.**
