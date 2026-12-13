---
name: media-curator
description: Fetch authentic archival photos (official Wikipedia article lead image) and Vision-screened Pixabay HD video clips & photos, rejecting all cheesy AI-slop stock clichés.
---

# Media Curator Skill

## Media Mix Standard (Per 60s Video)
- **Real Archival Photo / Document (`use_source_image: true`):** Pull the exact official Wikipedia article lead image ONCE per video when available.
- **Vision-Screened Pixabay HD Video Clips & Photos (3–5 assets):** Every query must be concrete, visual, 2–4 English words (e.g., `"central bank architecture"`, `"ocean cargo ship"`, `"vintage typewriter keys"`, `"person checking smartphone"`).
- **Mandatory 2×2 Vision Relevance Gate:** Before downloading any Pixabay clip/photo, inspect a 2×2 numbered thumbnail sheet via Vision LLM (`nemotron-3.5-super-vl` / Gemini Vision). Strictly reject: `"ACCESS GRANTED"` hacker screens, hooded hackers, Matrix binary rain, cartoon astronauts, landfills, chewing gum, flowers, water bottles, watermarks, or empty dark frames. If `pick == 0`, skip media and use bespoke tactile typography or custom 2D vector art instead!
