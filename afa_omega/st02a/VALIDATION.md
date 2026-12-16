# AFA-Ω ST02-A: Independent integrity gates

**Scope:** Verify the existing 30-second, 640x360, 12fps animation sketch. This is a review-only branch stacked on ST02 Draft PR #6. No renderer changes, Actions workflow, schedule, cloud render, publication or paid service.

## Offline reproduction

Requires Python 3.11+, Pillow, and FFmpeg/ffprobe for MP4 checks. From repository root, generate files and validate manually:

    python3 -I afa_omega/st02a/test_validate.py -v
    python3 -I afa_omega/st02/proof.py --out /tmp/st02
    ffmpeg -hide_banner -nostdin -y -framerate 12 -i /tmp/st02/frame_%04d.png -i /tmp/st02/score.wav -c:v libx264 -threads 2 -pix_fmt yuv420p -preset veryfast -crf 23 -c:a aac -b:a 96k -t 30 -movflags +faststart /tmp/st02.mp4
    python3 -I afa_omega/st02a/validate.py /tmp/st02 --video /tmp/st02.mp4 --decode-video

The validator is bounded to 360 frames, an 8 MiB PNG, a 2 MiB manifest, a 4 MiB WAV, and a 50 MiB MP4. External decoder calls have 20- and 50-second timeouts. It checks exact filenames and manifest hashes, PNG decoding/dimensions, WAV format/duration, MP4 streams/metadata and optional complete decode.

## Actual local validation on 2026-12-16

- 8/8 tests passed: positive sample, modified PNG, missing PNG, unexpected PNG, modified WAV, invalid manifest FPS, malicious traversal-like manifest filename and symlinked image.
- 360/360 PNG SHA-256 digests matched and all images decoded; there were 360 distinct PNG hashes.
- Manifest SHA-256: 14e0d111a14e08c83cea28488e220d58615878fba7feb769e2fbe0627ba23220.
- WAV: 16,000 Hz mono 16-bit PCM, 480,000 samples for 30 seconds; SHA-256 matched manifest.
- Existing MP4: 640x360 H.264 video at 12fps, 360 frames, 30 seconds, one AAC track, 443,316 bytes; full FFmpeg decode succeeded.
- MP4 SHA-256: d3761687ba7566e361b51d659341e868c0890b601af03f8e9e5848c140b0ac56.
- Git blob SHA-1 of exact locally tested validator: 6dd9c1d1e2cc074a85d006dc38f9a133b5f10706.
- Git blob SHA-1 of exact locally tested tests: 8bf1c0cec3b3a01a061a5314c7dfac01fcd6f4df.

These are **local tests**, NOT GitHub Actions CI or external artistic assessment. The MP4 is not a GitHub-hosted workflow artifact.

## Limitations

The manifest is self-declared and not cryptographically authenticated by an independent trusted party. Someone altering both assets and manifest can recompute hashes. Decoding MP4 proves playback integrity, not equality of decoded frames to the original PNGs, nor originality, quality, festival qualification or expected revenue.

Next research gate: human artistic appraisal of characters/acting/storytelling and a separate permission/resource review for native HD/Blender rendering. No merge, public upload, new schedule, rights transfer, or extra spending.
