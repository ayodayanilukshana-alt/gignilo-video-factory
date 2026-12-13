---
name: github-publisher
description: Render final 1080x1920 H.264 MP4, master audio to -14 LUFS, verify with FFprobe, upload to private gignilo-media Releases, and save social upload packs to Turso.
---

# Publisher Skill

1. Render silent H.264 MP4 (`--codec=h264 --crf=18 --pixel-format=yuv420p --muted`).
2. Mix voice + sidechain-ducked 118 BPM editorial music + cut SFX + 2-pass linear `-14 LUFS` loudnorm and copy-mux into final MP4 (`+faststart`).
3. Verify with `ffprobe` (1080×1920, audio present, duration within bounds).
4. Upload MP4 + cover contact sheet to private `gignilo-media` GitHub Releases (`v-YYYYMMDD`).
5. Generate platform-native Title, Caption, Pinned Comment (with source attribution & tracked `/go/<code>` link), and Hashtags in Turso `vf_posts`, and mark `vf_videos.status = 'ready'`.
