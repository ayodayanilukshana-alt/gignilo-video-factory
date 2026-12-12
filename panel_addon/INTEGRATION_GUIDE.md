# Cloudflare Pages Admin Panel — Video Studio Integration

1. Copy `panel_addon/functions/api/studio/` into your existing Cloudflare Pages repo under `functions/api/studio/`.
2. Copy `panel_addon/studio.html` into your existing Cloudflare Pages public folder (accessible at `https://gignilo-admin.pages.dev/studio.html`, and add a `🎬 Video Studio` nav link to it in `index.html`).
3. Add 3 Environment Variables in Cloudflare Pages -> Settings -> Environment variables:
   - `GH_REPO` = `ayodayanilukshana-alt/gignilo-video-factory`
   - `GH_DISPATCH_TOKEN` = Fine-grained GitHub PAT with `Actions: Read and write` on `gignilo-video-factory`
   - `MEDIA_REPO` = `ayodayanilukshana-alt/gignilo-media`
   - `MEDIA_REPO_PAT_READ` = Fine-grained GitHub PAT with `Contents: Read-only` on `gignilo-media`
