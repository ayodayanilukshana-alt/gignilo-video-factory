---
description: Produce today's multi-language GIGNILO slate (Sri Lanka Sinhala + India Hinglish YouTube Shorts + Global English Shorts/TikTok + WhatsApp/FB Text Packs)
---

# /batch-daily Workflow

Run `/produce-video` sequentially for each active Wave 1 slot:
1. `tt_lk` (Sri Lanka TikTok — Sinhala)
2. `yt_in` (India YouTube Shorts — Hinglish)
3. `yt_gl` (Global YouTube Shorts — English)
4. `tt_gl` (Global TikTok — English, distinct style & hook)
5. Run `python -m factory.cli produce --slot text` for daily WhatsApp Channel broadcast + Native Sinhala FB Group post.
6. Run `python -m factory.cli produce --slot package` to repackage IG Reels & FB Page packs from `yt_gl`.
