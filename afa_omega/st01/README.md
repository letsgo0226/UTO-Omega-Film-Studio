# AFA–Ω ST01: original 12-second procedural animatic

A deliberately small, editable **timed storyboard** for the original working-title **The Tide and the Luminous Seed**. It uses four 3-second shots at 12 fps (144 frames), 480×270 pixels. It is **not** an award-level animation or an existing Blender feature; it prioritizes story timing, clarity and reproducibility over rendering detail.

Story beats:
1. Alone: a tiny original ocean spirit lives with a shrinking tide.
2. Discovery: a luminous seed is stranded beyond the water.
3. Choice: the spirit reaches out with its remaining current.
4. Hope: the tide joins the seed; the story remains ambiguous rather than presenting a guaranteed reward for sacrifice.

Run offline (Python 3 with Pillow):
\`\`\`bash
python3 -I afa_omega/st01/animatic.py --out /tmp/afa-animatic
python3 -I afa_omega/st01/test_animatic.py -v
ffmpeg -y -framerate 12 -i /tmp/afa-animatic/frame_%04d.png -an -c:v libx264 -pix_fmt yuv420p /tmp/afa-animatic.mp4
ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1 /tmp/afa-animatic.mp4
\`\`\`
This is an **offline, manual** workflow; no GitHub Actions workflow, new schedule, public release or YouTube upload is activated. The 144-frame output is a proposal for a director to review, not a film ready for festival submission.

The PNG SHA-256 manifest lets a later integration verify captured frames. However, exact visual reproducibility across different Pillow versions/platforms is not assumed; recorded output hashes must be checked in their environment. The work does not automatically satisfy the artistic rubric in the parent ST00 research PR.

Next review gate: human feedback on character silhouette, composition, clarity of motivation and emotional progression, before allocating Blender rendering time.
