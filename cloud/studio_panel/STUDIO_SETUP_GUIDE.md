# GIGNILO Video Studio Panel + Overnight Autopilot Setup (3 Minutes)

## 1. Deploy Studio Panel on Cloudflare Pages (Free Tier)
1. In Cloudflare Dashboard -> **Workers & Pages -> Create -> Pages -> Connect to Git** (select `gignilo-video-factory`).
2. Set **Root directory (Build output directory)**: `cloud/studio_panel` (Build command: leave empty!).
3. Add these **Environment Variables** (Production & Preview):
   - `TURSO_URL` = your Turso DB URL (`libsql://...` or `https://...`)
   - `TURSO_TOKEN` = your Turso auth token
   - `ADMIN_PANEL_KEY` = pick any strong private password (used inside Studio Panel header)
   - `MEDIA_REPO_PAT` = your GitHub PAT with `repo` + `actions:write` scope (streams private MP4s & triggers workflows!)
   - `FACTORY_REPO` = `ayodayanilukshana-alt/gignilo-video-factory`
   - `DEFAULT_GIGNILO_URL` = `https://t.me/GigniloBot` (or your Linktree/Telegram Hub URL)
4. Click **Deploy**! You now get:
   - Your private **Video Studio Dashboard** at `https://<your-pages-domain>/`
   - Your **Tracked Bio-Links** at `https://<your-pages-domain>/go/tt_lk_01`, `/go/yt_in_01`, `/go/yt_gl_01`, `/go/tt_gl_01`, etc.!

## 2. Optional GitHub Secrets for Daily Telegram Alerts & Custom `/go` Domain
In GitHub Repo -> **Settings -> Secrets and variables -> Actions**, optionally add:
- `GIGNILO_GO_BASE` = `https://<your-pages-domain>/go` (so every pinned comment uses your live click-tracking URL!)
- `STUDIO_PANEL_URL` = `https://<your-pages-domain>/`
- `ADMIN_TG_BOT_TOKEN` + `ADMIN_TG_CHAT_ID` (receives 1 daily morning Telegram summary when all videos are ready!)

## 3. Daily Autopilot Schedule
`.github/workflows/daily-autopilot.yml` runs automatically every night at **01:30 AM IST (20:00 UTC)** — producing `tt_lk`, `yt_in`, `yt_gl`, `tt_gl`, repackaging `ig_gl`, `fb_page`, `ig_in`, and generating daily WhatsApp (`wa_lk`) & Facebook Group (`fb_group`) text packs!
