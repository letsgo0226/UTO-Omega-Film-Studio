# AFA-Ω ST00 — Award-level animation research specification

**Status:** research-only, non-deployable design and test plan. The goal is competitive artistic craft, not a claimed award or guaranteed festival eligibility.

## 1. Baseline (verified from GitHub)
- Draft PR #1 (`film-01-npr-prototype`): 640×360, 24 fps, 72 frames (3 seconds), simple Blender EEVEE emission-material ocean spirit, camera and bubbles.
- Its GitHub Actions run `46718626022` was **cancelled**, and no successful rendered MP4 has been verified. This is **not** an award-level film.
- PR #2 contains an offline CT-Ω clock/PNG queue prototype; PR #3 contains a finite mirror-operator prototype. Neither is proof of sustained full-film rendering. Keep all three branches and histories intact.

## 2. Creative aim
Develop a distinct original animation short inspired by the philosophical question *“Cosmic Love Is The Solution For Everything”* without making that proposition a proven theorem or substituting narration for drama. Choose one small, emotionally consequential story with visually legible character motivation and a clear beginning, change, and resolution. The seven previously proposed CLU-Ω concepts are development seeds, not licensed external IP.

**Pilot concept:** an original ocean spirit encounters a stranded luminous seed. Its instinct to preserve its own shrinking pool conflicts with helping another life. The spirit chooses to share its last current; a new tide arrives, but the story need not claim that all sacrifices are rewarded. No imitation of protected character designs.

## 3. Stage gates
1. **ST00 (this PR):** creative brief, technical risk register, objective acceptance manifest and local checks.
2. **ST01:** 10–15-second storyboard/animatic in low-cost format. Establish character silhouettes, color script, shot purpose, timing and emotional turning point. Require human creative review before deciding the design is final.
3. **ST02:** 30–60-second *proof-of-craft* excerpt, native 1080p as budget permits, with staged animation, camera language, light/shadow, hand-designed sound and consistent visual style. Use small render batches, measured runtime, verified downloadable artifact and checksums.
4. **ST03:** complete original 3–10-minute short with dramatic arc, original scoring, subtitles, and sound mix; maintain edit decision list and asset licenses.
5. **ST04:** independent artist feedback, blind audience reactions, continuity/technical QC and festival eligibility verification for the **specific edition and publication path**.
6. **STΩ:** only if quality and resources justify it, investigate feature-length production and distribution. No guaranteed prize, monetization or passive income.

## 4. Internal artistic review rubric (100 points; *not* an Oscar/Annecy scoring rule)
| Axis | Weight | Review evidence |
| --- | ---: | --- |
| Story and emotional impact | 20 | Character choice, test screening comments, clear payoff |
| Originality and philosophical depth | 15 | Original treatment, precise non-didactic premise |
| Art direction and visual identity | 15 | Character sheet, style frames, color script |
| Character acting and animation | 15 | Silhouette tests, blocking-to-polish comparisons |
| Cinematography and lighting | 10 | Shot intent, color/lighting continuity |
| Sound design, music and dialogue | 10 | Original rights-cleared stems, intelligible mix |
| Editing and pacing | 10 | Timed animatic, picture-lock review |
| Technical completeness | 5 | Reproducible export, integrity and playback checks |

Weights express priorities, not objective aesthetic truth. A high self-assigned score cannot certify award-level quality: external human evaluation is required.

## 5. Measurable technical acceptance gates
- FPS and frame count checked against duration: `frame_count ≈ round(fps * duration)` with explicit handling of VFR audio and fractional framerates.
- Output resolution and codec verified with `ffprobe`; playback checked end-to-end, not merely by exit code.
- Audio tracks, captions, loudness, peak, clipping, dialog/music rights and accessibility logged separately.
- Manifest tracks each source asset's identity, license/provenance and hash; no copyrighted third-party voice, music, designs or footage without proper permission.
- Deterministic content hashes include *scene file bytes, dependent asset bytes, renderer version, render settings, frame number, color management and all nondeterministic seed settings*. CT-Ω caching may skip only work with a verified exact cache key and valid output digest.
- Resolution-independent geometry is beneficial but not synonymous with holomorphic analytic continuation. A finite video alone cannot uniquely reconstruct missing detail.
- Upload only artifacts with an actual verified URL, retention and access requirements. No fictitious MP4 links or unsupported feature-film claims.

## 6. Resource, CI and publishing boundaries
The first Blender workflow in PR #1 was cancelled before a verified render; diagnose that separately before any re-run. Prefer headless-compatible render engines, short tests, explicit timeouts, limited RAM, action pinning, read-only GITHUB_TOKEN, no arbitrary external inputs, and no secrets. Actions may incur quotas; do not add recurring schedules, polling loops or paid services.

GitHub repositories and PRs do not themselves imply YouTube publishing rights or festival eligibility. Confirm 2026–2027 current primary-source Oscar, Annecy, platform and AI-assistance rules before distribution. AI tools must not erase human creative authorship or fabricate audience acclaim. Do not auto-upload, merge, release, pay for services or submit to festivals.

## 7. Exit evidence for this stage
This PR provides a specification and machine-readable review rubric, plus an offline test verifying the rubric sums to 100 and gates have distinct stages. It is *not* a film deliverable or a Blender integration.
