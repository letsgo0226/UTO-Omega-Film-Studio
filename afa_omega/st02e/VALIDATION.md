# AFA–Ω ST02-E · Full 30-second native-1080p technical assembly (2026-12-18)

**Technical milestone completed locally; NOT an award-quality film or authorized public release.** This is a stacked Draft PR on ST02-D #10, preserving the ST00–ST02-D branches, original renderer, earlier audio and all prior failed/successful evidence. No repository merges or new scheduled workflows were made.

## Actual output, not a proposal

- Locally rendered **360 native 1920×1080 RGB PNG images**, frame indices 0000–0359, at 12 FPS. Rendering used unchanged ST02-C batching, 45 total 8-frame batches, with a bounded checkpoint. The original first 8-frame archive was retained as the starting snapshot.
- Existing ST02-D strict pinned audit returned **360/360 frames verified**, `complete_image_set=true`; its `release_ready=false` remains correct, since this is only a technical image gate.
- Local FFmpeg built a **30.000000-second H.264/AAC MP4**, 1920×1080, 12 FPS, 360 video frames and one 16-kHz mono AAC audio track, **1,385,867 bytes**.
- Both streams decoded successfully end-to-end without FFmpeg errors. The AAC bitstream was copied unchanged from the original ST02 30-second MP4, verified via identical ADTS packet stream SHA-256.
- A new pinned `assemble.py` performed the entire audit → source-audio hash check → FFmpeg encoding → ffprobe → complete audio/video decode → AAC stream comparison → atomic output publication. One complete end-to-end invocation passed; no output was overwritten.
- **11/11 new offline unit tests passed**, with negative tests for duration, dimensions, frame count, audio metadata, double audio, wrong source pin, incomplete provenance, and output overwrite.

## Exact evidence and independent source bounds

| Evidence | SHA-256 |
|---|---|
| ST02-B renderer file `render_hd.py` | `5d57e458cd83c9134d1af96dc6c8fb2af39cd61fb2627dbfa36a3cc80705f2ca` |
| Final 360-frame `manifest.json` | `a642b7412df0e4cbc3a5d10d5d07a36c8b3c9db9ce50041dfa5471327dac6676` |
| Prior 30-second ST02 MP4 (sound source) | `d3761687ba7566e361b51d659341e868c0890b601af03f8e9e5848c140b0ac56` |
| Copied AAC ADTS stream digest (before and after) | `7a779707a7bbf8917bba293c8b3d14541ee9d546a5dea7b7ad1554029a63014f` |
| Final 30-second 1080p MP4 | `e1dfe3c410f0a10a1db843be1b8374ec934203b08d961ef163a98312fae596c0` |
| Exact locally tested ST02-E assembler `assemble.py` | `3292f09c4a907d6a089fe8f8975214ad66e7f8c9eb52862548be9bbcfbdf3f0a` |
| Exact locally tested unit tests `test_assemble.py` | `707fb28b120e8489730bb9ecaa444a3c0664404dcde89d7bf10167966e5abb37` |

The tested new files were additionally cross-checked against remote Git blob SHA-1:
`assemble.py` = `88131f8f5cdf694003b57f3dfe2d0ea6f23ac177`;
`test_assemble.py` = `479db731cd0f061231afa8e60b3a47aed998f742`.

## Manual, offline reproducibility

Requires local Python >=3.11, Pillow, FFmpeg/ffprobe and a POSIX local filesystem. Start from *reviewed* ST02-D files; the downloaded video and 360 PNGs are generated artifacts, **not GitHub Actions artifacts**.

```bash
python3 -I afa_omega/st02e/test_assemble.py -v
# If not already rendered, generate 360 PNGs through ST02-C manually in bounded batches of up to 8.
python3 -I afa_omega/st02e/assemble.py \
  --frames /path/to/fully-rendered-frames \
  --renderer afa_omega/st02b/render_hd.py \
  --original-mp4 /path/to/original-st02-preview.mp4 \
  --out /path/to/new-film.mp4 \
  --manifest-sha256 a642b7412df0e4cbc3a5d10d5d07a36c8b3c9db9ce50041dfa5471327dac6676 \
  --renderer-sha256 5d57e458cd83c9134d1af96dc6c8fb2af39cd61fb2627dbfa36a3cc80705f2ca \
  --original-mp4-sha256 d3761687ba7566e361b51d659341e868c0890b601af03f8e9e5848c140b0ac56
```

The digest pins are examples for this reviewed snapshot. **Do not derive the trusted expected digest from the same untrusted manifest**; independent custody is still not provided. The pipeline uses on-disk files and is NOT resistant to a malicious operator with write access or hostile concurrent filesystem mutation. Rebuilt MP4 bytes can vary across FFmpeg versions even if frames and sound source are identical.

## Artistic, safety and submission limitations

The film retains stylized procedural graphic art, limited character motion and a simple synthesized soundtrack: **native 1080p is not award-level direction, animation or visual sophistication**. At 12 FPS it has not undergone 24 FPS motion design or professional mastering. Real audience screenings, independent artistic direction, sound mixing, copyright/AI-authorship verification and current festival-specific submission eligibility have **not** been performed. In particular, `technical_assembly_passed=true` does **not** mean `release_ready=true`.

There is **no successful GitHub Actions CI run for this PR**, no new cloud workflow, no paid compute, no merge, no scheduled action, no public YouTube release, and no festival submission. Continue only after human review and permission.
