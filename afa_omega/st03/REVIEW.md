# AFA–Ω ST03-00 — Film-story, performance and editing review

**2026-12-18. Research-only Draft PR.** Reference: the actually inspected 30-second ST02-E movie (MP4 SHA-256 `e1dfe3c410f0a10a1db843be1b8374ec934203b08d961ef163a98312fae596c0`). The **existing video is NOT modified** by this PR. The five-shot changes in `shot_plan.json` are a **new proposed direction**, not rendered footage or an award certification.

## Direct visual findings

The original film depicts a turquoise aquatic spirit at the left side of a star-lit blue shore, a warm glowing oval seed at the right, a changing waterline, and a sequence of small luminous water particles toward the seed. The movie is a genuine native 1920×1080, 12fps, 360-frame, 30-second H.264/AAC deliverable. However, the five existing six-second phases mostly share the **same distant wide view**, the character retains approximately the same friendly expression, and the seed's physical vulnerability is not readily legible. More pixels do not by themselves improve character acting or dramatic clarity.

These observations are a preliminary analytical editorial judgment from the actual frames; **independent human professional and audience reviews have NOT occurred**.

## Descriptive measurements, not artistic scores

The independent local measurement tool `measure_reference.py` decodes the **pinned, exact MP4** with FFmpeg, resizes to 320×180 gray using area filtering, measures mean absolute frame-to-frame pixel differences and per-six-second decoded 16kHz-mono audio RMS. The exact local measurements were committed in `reference_metrics.json`:

| Phase | Time | Mean frame-to-frame difference (8-bit pixel units) | Sound RMS / full-scale |
|---|---|---:|---:|
| Ebb | 0–6s | 0.25275 | 0.084847 |
| Discovery | 6–12s | 0.35651 | 0.088342 |
| Hesitation | 12–18s | 0.34277 | 0.088349 |
| Gift | 18–24s | 0.85078 | 0.088363 |
| Hope | 24–30s | 0.84211 | 0.080165 |

The later illuminated-water phases show more pixel change; this is **not proof they are artistically better**, and audio RMS is not professional loudness or mixing verification. The existing five timed phases do not amount to five compositionally distinct cinematic cuts.

## Reworked original story proposal

See `shot_plan.json` for the complete five new camera compositions, expressions, physical actions, sound intentions and human-review questions. Key improvements:

- Make the **receding water a real threat**, not an abstract decorative motion.
- Show that the **luminous seed is stranded** and in danger of drying out.
- Convey a **visible hesitation**: eye tracking, body withdrawal, a tail pause, then a costly deliberate choice. Do not maintain a constant smile.
- Stage a **physically readable transfer** of a finite current of water, with clear effort and consequence.
- End with **earned, open-ended hope**, not a magically guaranteed reward or a claim that a metaphysical proposition was proved.

This remains a **new original screenplay treatment**, not imitation of protected character art, film scenes or soundtrack. Philosophical inspiration from “Cosmic Love Is The Solution For Everything” is a narrative motif, not a scientific theorem or proof of universal problem-solving.

## Repeatable local checks

Run from the repository root with Python 3:

```sh
python3 -I afa_omega/st03/qa_replay.py \
  --plan afa_omega/st03/shot_plan.json \
  --metrics afa_omega/st03/reference_metrics.json
```

For full signal remeasurement, using only the verified original movie:

```sh
python3 -I afa_omega/st03/measure_reference.py /path/to/ST02E-original.mp4 \
  --metrics afa_omega/st03/reference_metrics.json
```

The latter requires local NumPy, ffmpeg and ffprobe. It refuses a video with the wrong SHA-256 or dimensions, a decode with missing frames, or a different measured five-section record. This is a bounded read-only analysis; it does not require GitHub Actions, cloud rendering or paid tools.

Locally tested: a detailed analysis prototype passed **7/7** structural signal tests, and an extended scene-plan prototype passed **5/5** structural tests. The committed concise `qa_replay.py` and `measure_reference.py` were separately checked by exact Git blob SHA against their locally exercised copies. The locally tested concise consistency checker accepts the five-shot reference schema and rejects a wrong 24fps-as-existing claim. **These are local results, not GitHub CI**; no artist or viewer approval is inferred from unit tests.

## Director / human acceptance gates

Before authoring a new high-resolution film, show a timed animatic to at least two independent viewers **without explaining the plot**. Ask who wants what, what threatens the seed, what the protagonist sacrifices and what actually changes. Record misunderstandings. Separately test silent silhouette acting, camera-specific shot distinction, original/authorized sound, captions, and rights. A proposed 30s / **24fps** version means **720 genuinely designed timeline frames**, not automatic doubling of the existing 12fps footage.

**Authorization boundary:** no more spending, automated GitHub Actions, schedule, PR merge, YouTube publication, film-festival submission, professional award claims, or paid rendering in this research PR. The existing ST00–ST02-E history is preserved; `release_ready=false` remains in force.
