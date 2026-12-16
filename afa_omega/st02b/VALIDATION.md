# AFA–Ω ST02-B — Native 1080p procedural sampling (offline)

**Status:** small review-only prototype stacked on ST02-A Draft PR #7, which itself depends on ST02 #6, ST01 #5, and ST00 #4. This is NOT a full 1080p film, not a professional art-quality certificate, and not a Blender render.

## Why the distinction matters

The existing ST02 generator produces 640×360, 12 FPS, 30 seconds. Simple Lanczos interpolation creates a larger file without new scene-level detail. This separate prototype computes the sky gradient, geometry, glow, and motion paths **directly at 1920×1080 output coordinates**, so it is a native-resolution procedural raster computation rather than an upscale of the old PNGs. It does **not** create new human-authored acting, narrative beats or detailed artistic assets, and is not analytic continuation of a holomorphic image.

Only five representative frame indices were rendered locally: 0, 72, 144, 216, 288 (one at the start of each original 6-second section). The rest of the 360-frame timeline was NOT rendered at HD. No HD MP4 exists.

## Reproduce locally

Requires Python 3 and Pillow. From the repository root:

    python3 -I afa_omega/st02b/test_render_hd.py -v
    python3 -I afa_omega/st02b/render_hd.py --out /tmp/afa-st02b --frames 0 72 144 216 288

The generator enforces **at most eight unique frames per invocation**, selected only from indices 0–359. It writes SHA-256 hashes in a manifest, plus explicit flags stating the complete HD film and artistic review have NOT been completed.

## Actual local verification (2026-12-16)

- **5/5 tests passed**, verifying shot boundaries, source determinism, actual 1920×1080 raster size, non-equivalence to low-resolution resampling, input bounds and resource estimates.
- Five 1920×1080 PNGs generated, decoded, and SHA-256-hashed. The five local image digests are:
  - 0000: 0c43988aeb753d7634711ad64823fd7dcdc11a4be6c95f3dddaa2ad658cc4409
  - 0072: e9be5a925b09b2646809003b31e6c5a8cf9d307f1a9868cd7df9bb072d256678
  - 0144: 8c3fef7e3980b0479a352ca6709c77311e80a85ad7a3ce94f1bd63789fafe31b
  - 0216: 50cb588ad19a7abc8100bedd6a7ffc8f45a126c6505f6349e6938121eda96a2d
  - 0288: cec6dc6984e2c07e6e63dcc5d38e263be35201937a66385d8bf7735573918161
- Manifest SHA-256: 6904ac5f9f36fb2291bf72db874eb105574351545e7204c73e37305506608383.
- 1080p RGB raw-frame arithmetic: **6,220,800 bytes per frame**. A theoretical 360-frame all-in-memory RGB stack would be **2,239,488,000 bytes**, 9× the pixel count of 640×360. These figures are arithmetic only, NOT actual RAM consumption, encoded file size, runtime or GitHub billing.
- Exact tested source Git blob SHA-1: 31c295dd95e62361ab3a1ac01422edcee7856b86.
- Exact tested test-file Git blob SHA-1: a30f16ca255b736c05c2b9ba17ade2f4a48ee770.

## Review blockers

This isolated renderer uses basic procedural silhouettes and simplistic movement. It is **not** a proper multi-layer compositing production system; the existing ST02 audio, sound and film-edit pipeline have NOT been rebuilt at 1080p. Additional human art-direction, story, licensing and resource reviews are required.

No GitHub Actions CI run, new schedule, remote compute, merge, release, festival submission, YouTube upload or paid service is authorized or initiated by this branch. Historical modules/PRs are preserved. Local generated outputs are not GitHub-hosted workflow artifacts.
