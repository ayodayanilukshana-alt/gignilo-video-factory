# GIGNILO Auto-Video Factory (Phase 1: Foundations)

Zero-VPS, $0-infrastructure short-form video factory powered by **GitHub Actions + Turso + RelayModels + Free TTS + Remotion + FFmpeg**.

> **Safety Guarantee:** This repository is 100% isolated from the live GIGNILO V1.5 Brain/Bot. It only reads `mirror_jobs` and writes to additive `vf_*`, `story_memory`, `job_feature_log`, and `reference_styles` tables.

## Phase 1 Exit Checklist
1. Push this repo to a **Public** GitHub repository named `gignilo-video-factory`.
2. Create a **Private** GitHub repository named `gignilo-media` (for MP4 storage via Releases + reference clips + brand assets).
3. Add the required GitHub Actions Secrets (Settings -> Secrets and variables -> Actions).
4. Run **Actions -> `phase1-test` -> Run workflow**:
   - Mode `init_db` — applies `cloud/003_video_factory.sql` to Turso cleanly.
   - Mode `pron_lab` — tests Sinhala (`ගිග්නිලෝ`), Hinglish (`गिग्नीलो`), and English (`Gig-nee-lo`) TTS voices & uploads samples to `gignilo-media`.
   - Mode `smoke_render` — runs full TTS -> Alignment -> Glyph Gate -> Remotion 1080x1920 render -> FFmpeg `-14 LUFS` mix -> `nemotron-3.5-super-vl` Visual QC -> uploads MP4 to `gignilo-media` Releases!
