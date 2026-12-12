-- GIGNILO Auto-Video Factory: Additive Cloud Migration (Safe for Live V1.5 Bot)
-- NEVER drops or alters existing bot tables.

CREATE TABLE IF NOT EXISTS reference_styles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    ref_url TEXT,
    fingerprint TEXT UNIQUE,
    dna_json TEXT NOT NULL,
    dna_version INTEGER NOT NULL DEFAULT 1,
    contact_sheet_url TEXT,
    extract_model TEXT,
    confidence REAL DEFAULT 1.0,
    status TEXT NOT NULL DEFAULT 'review' CHECK (status IN ('review', 'smoke_failed', 'ready', 'retired')),
    enabled INTEGER NOT NULL DEFAULT 0,
    use_count INTEGER NOT NULL DEFAULT 0,
    last_used_at TEXT,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS vf_source_facts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    genre TEXT NOT NULL,
    region TEXT NOT NULL DEFAULT 'ww',
    title TEXT NOT NULL,
    url TEXT NOT NULL UNIQUE,
    host TEXT,
    extract TEXT NOT NULL,
    license_note TEXT,
    used INTEGER NOT NULL DEFAULT 0,
    fetched_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS story_memory (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    topic_hash TEXT NOT NULL,
    entity_keys TEXT NOT NULL DEFAULT '[]',
    genre TEXT NOT NULL,
    hook_archetype TEXT NOT NULL,
    hook_text TEXT,
    hook_sig TEXT,
    source_id INTEGER,
    bridge_type TEXT,
    account TEXT NOT NULL,
    lang TEXT NOT NULL,
    video_id INTEGER,
    featured_job_ids TEXT DEFAULT '[]',
    status TEXT NOT NULL DEFAULT 'planned' CHECK (status IN ('planned', 'rendered', 'published', 'void')),
    used_on TEXT,
    last_used_at TEXT,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE UNIQUE INDEX IF NOT EXISTS ux_story_topic ON story_memory(topic_hash) WHERE status != 'void';
CREATE INDEX IF NOT EXISTS ix_story_genre ON story_memory(account, genre, used_on);

CREATE TABLE IF NOT EXISTS job_feature_log (
    job_id INTEGER PRIMARY KEY,
    video_id INTEGER,
    account TEXT,
    reserved_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS vf_slots (
    slot_key TEXT PRIMARY KEY,
    label TEXT NOT NULL,
    account TEXT NOT NULL,
    kind TEXT NOT NULL CHECK (kind IN ('video', 'card', 'text')),
    region TEXT NOT NULL,
    lang TEXT NOT NULL,
    local_time TEXT NOT NULL,
    utc_time TEXT NOT NULL,
    days_mask INTEGER NOT NULL DEFAULT 127,
    link_code TEXT,
    enabled INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS vf_videos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    slot_key TEXT NOT NULL,
    target_date TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'planned' CHECK (status IN (
        'planned', 'scripting', 'voicing', 'rendering', 'qc', 'repairing',
        'ready', 'needs_review', 'uploaded', 'failed', 'voided'
    )),
    attempt INTEGER NOT NULL DEFAULT 1,
    is_reserve INTEGER NOT NULL DEFAULT 0,
    story_id INTEGER,
    style_id INTEGER,
    genre TEXT,
    script_json TEXT,
    props_hash TEXT,
    voice_engine TEXT,
    align_rung INTEGER,
    qc_score INTEGER,
    qc_flags TEXT,
    mp4_url TEXT,
    release_tag TEXT,
    asset_name TEXT,
    cover_url TEXT,
    duration_s REAL,
    size_bytes INTEGER,
    run_url TEXT,
    error TEXT,
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    ready_at TEXT,
    uploaded_at TEXT,
    live_url TEXT
);
CREATE UNIQUE INDEX IF NOT EXISTS ux_vf_active ON vf_videos(slot_key, target_date) WHERE status NOT IN ('voided', 'failed');
CREATE INDEX IF NOT EXISTS ix_vf_day ON vf_videos(target_date, slot_key);

CREATE TABLE IF NOT EXISTS vf_posts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    video_id INTEGER,
    slot_key TEXT NOT NULL,
    target_date TEXT NOT NULL,
    kind TEXT NOT NULL CHECK (kind IN ('video_post', 'wa_block', 'x_thread', 'fb_group_card')),
    title TEXT,
    caption TEXT,
    pinned_comment TEXT,
    hashtags TEXT,
    tracked_url TEXT,
    body TEXT,
    image_url TEXT,
    status TEXT NOT NULL DEFAULT 'ready' CHECK (status IN ('ready', 'uploaded', 'void')),
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE UNIQUE INDEX IF NOT EXISTS ux_vf_post_active ON vf_posts(slot_key, target_date) WHERE status != 'void';

CREATE TABLE IF NOT EXISTS vf_qc_reports (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    video_id INTEGER NOT NULL,
    pass_no INTEGER NOT NULL,
    model TEXT,
    score INTEGER,
    report_json TEXT,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS vf_pipeline_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    video_id INTEGER,
    ts TEXT NOT NULL DEFAULT (datetime('now')),
    stage TEXT NOT NULL,
    state TEXT NOT NULL CHECK (state IN ('start', 'ok', 'warn', 'fail')),
    detail TEXT
);
CREATE INDEX IF NOT EXISTS ix_vf_events_ts ON vf_pipeline_events(id DESC);

CREATE TABLE IF NOT EXISTS vf_pron_dict (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    lang TEXT NOT NULL,
    written TEXT NOT NULL,
    tts_text TEXT NOT NULL,
    locked INTEGER NOT NULL DEFAULT 0,
    UNIQUE (lang, written)
);

CREATE TABLE IF NOT EXISTS vf_model_routes (
    stage TEXT NOT NULL,
    rank INTEGER NOT NULL,
    model TEXT NOT NULL,
    ratio REAL NOT NULL DEFAULT 0.1,
    enabled INTEGER NOT NULL DEFAULT 1,
    timeout_s INTEGER NOT NULL DEFAULT 60,
    max_tokens INTEGER,
    PRIMARY KEY (stage, rank)
);

CREATE TABLE IF NOT EXISTS vf_llm_cache (
    key TEXT PRIMARY KEY,
    response TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS vf_cost_ledger (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    day TEXT NOT NULL,
    stage TEXT NOT NULL,
    model TEXT NOT NULL,
    tokens_in INTEGER DEFAULT 0,
    tokens_out INTEGER DEFAULT 0,
    ratio REAL NOT NULL,
    wt REAL NOT NULL,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE INDEX IF NOT EXISTS ix_vf_cost_day ON vf_cost_ledger(day);

CREATE TABLE IF NOT EXISTS vf_music (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    filename TEXT NOT NULL UNIQUE,
    url TEXT,
    license TEXT NOT NULL,
    license_proof_url TEXT,
    bpm INTEGER DEFAULT 104,
    energy REAL DEFAULT 0.5,
    last_used_at TEXT
);

CREATE TABLE IF NOT EXISTS vf_voice_calibration (
    lang TEXT NOT NULL,
    voice TEXT NOT NULL,
    words_per_sec REAL NOT NULL,
    samples INTEGER NOT NULL DEFAULT 1,
    PRIMARY KEY (lang, voice)
);

-- ===================== SEED DEFAULT 8 SLOTS (IST/SLST UTC+5:30) =====================
INSERT OR IGNORE INTO vf_slots (slot_key, label, account, kind, region, lang, local_time, utc_time, link_code) VALUES
('wa_lk',    'WhatsApp Channel',      'GIGNILO WA',        'text',  'lk', 'si', '07:45', '02:15', 'wa_lk_01'),
('tt_lk',    'TikTok Sri Lanka',      '@gignilo.lk',       'video', 'lk', 'si', '08:00', '02:30', 'tt_lk_01'),
('tt_in',    'TikTok India',          '@gignilo.in',       'video', 'in', 'hi', '12:00', '06:30', 'tt_in_01'),
('yt_gl',    'YouTube Shorts',        'GIGNILO YT',        'video', 'ww', 'en', '18:00', '12:30', 'yt_gl_01'),
('ig_gl',    'Instagram Reels',       '@gignilo',          'video', 'ww', 'en', '19:30', '14:00', 'ig_gl_01'),
('fb_page',  'Facebook Page Reel',    'GIGNILO Page',      'video', 'ww', 'en', '20:00', '14:30', 'fb_lk_01'),
('fb_group', 'Facebook Group SL',     'GIGNILO Earners SL','card',  'lk', 'si', '21:00', '15:30', 'fb_lk_02'),
('x_gl',     'X Daily Thread',        '@gignilo',          'text',  'ww', 'en', '21:30', '16:00', 'x_gl_01');

-- ===================== SEED RELAYMODELS ROUTING TABLE (Section 3.2) =====================
INSERT OR IGNORE INTO vf_model_routes (stage, rank, model, ratio, max_tokens) VALUES
('story_seed',     1, 'deepseek-v4-flash',       0.1,   1200),
('story_seed',     2, 'qwen3.7-plus',            0.1,   1200),
('story_seed',     3, 'mimo-v2.6-flash',         0.1,   1200),
('dup_judge',      1, 'mimo-v2.5',               0.05,  150),
('dup_judge',      2, 'nemotron-3.5-lightning',  0.05,  150),
('dup_judge',      3, 'hy4flash',                0.001, 150),
('script_en',      1, 'qwen3.8-max',             0.3,   2400),
('script_en',      2, 'deepseek-v4.1-flash',     0.3,   2400),
('script_en',      3, 'qwen3.7-max',             0.2,   2400),
('script_si',      1, 'gemini-3.7-flash',        1.0,   2800),
('script_si',      2, 'gemini-3.8-flash',        1.0,   2800),
('script_si',      3, 'claude-haiku-4-5',        0.9,   2800),
('script_hi',      1, 'qwen3.8-max',             0.3,   2600),
('script_hi',      2, 'deepseek-v4.1-flash',     0.3,   2600),
('script_hi',      3, 'gemini-3.5-flash',        1.0,   2600),
('fact_check',     1, 'qwen3.7-max',             0.2,   1200),
('fact_check',     2, 'deepseek-v4-flash',       0.1,   1200),
('fact_check',     3, 'deepseek-v4-pro',         0.6,   1200),
('storyboard',     1, 'deepseek-v4.1-flash',     0.3,   3600),
('storyboard',     2, 'qwen3.7-max',             0.2,   3600),
('storyboard',     3, 'minimax-m3.1-flash',      0.3,   3600),
('art_direction',  1, 'qwen3.8-max',             0.3,   1600),
('art_direction',  2, 'deepseek-v4.1-flash',     0.3,   1600),
('style_pass1',    1, 'nemotron-3.5-super-vl',   0.001, 1400),
('style_pass1',    2, 'gemini-3.5-flash',        1.0,   1400),
('style_pass2',    1, 'gemini-3.7-flash',        1.0,   1800),
('style_pass2',    2, 'gemini-3.8-flash',        1.0,   1800),
('visual_qc',      1, 'nemotron-3.5-super-vl',   0.001, 1200),
('visual_qc',      2, 'gemini-3.5-flash',        1.0,   1200),
('visual_qc',      3, 'gemini-3.7-flash',        1.0,   1200),
('repair_plan',    1, 'deepseek-v4.1-flash',     0.3,   800),
('repair_plan',    2, 'qwen3.7-max',             0.2,   800),
('captions_en_hi', 1, 'qwen3.7-plus',            0.1,   1000),
('captions_en_hi', 2, 'mimo-v2.6-flash',         0.1,   1000),
('captions_si',    1, 'gemini-3.7-flash',        1.0,   1000),
('captions_si',    2, 'gemini-3.5-flash',        1.0,   1000),
('text_packs',     1, 'deepseek-v4-flash',       0.1,   1400),
('text_packs',     2, 'qwen3.7-plus',            0.1,   1400);

-- ===================== SEED PHONETIC PRONUNCIATION DICTIONARY =====================
INSERT OR IGNORE INTO vf_pron_dict (lang, written, tts_text, locked) VALUES
('en', 'GIGNILO',     'Gig-nee-lo',         1),
('en', '@GigniloBot', 'Gig-nee-lo Bot',     1),
('si', 'GIGNILO',     'ගිග්නිලෝ',           1),
('si', '@GigniloBot', 'ගිග්නිලෝ බොට්',      1),
('si', 'Telegram',    'ටෙලිග්‍රෑම්',         0),
('si', 'remote',      'රිමෝට්',             0),
('si', 'freelance',   'ෆ්‍රීලාන්ස්',         0),
('si', 'scam',        'ස්කෑම්',             0),
('hi', 'GIGNILO',     'गिग्नीलो',           1),
('hi', '@GigniloBot', 'गिग्नीलो बॉट',        1);

-- ===================== SEED VOICE CALIBRATION DEFAULTS =====================
INSERT OR IGNORE INTO vf_voice_calibration (lang, voice, words_per_sec) VALUES
('en', 'en-US-AndrewMultilingualNeural', 2.5),
('hi', 'hi-IN-MadhurNeural',             2.7),
('si', 'si-LK-SameeraNeural',            2.1);

-- ===================== SEED BUILT-IN STYLE DNA #1 (Paper-Editorial-01) =====================
INSERT OR IGNORE INTO reference_styles (name, fingerprint, dna_json, extract_model, confidence, status, enabled) VALUES (
    'Paper-Editorial-01',
    'builtin_paper_editorial_01',
    '{"schema":"gignilo.style-dna/1","id":"sd_builtin_01","name":"Paper-Editorial-01","palette":{"bg":["#F2EDE4","#0D1420"],"fg":["#14110F","#F2EDE4"],"accent":["#B6F23A","#2E86AB"],"roles":{"highlight":"accent0","chart":["accent1","fg0"],"danger":"#D93829"},"min_contrast":4.5,"mode_weights":{"light":0.65,"dark":0.35}},"surface":{"type":"paper","grain":0.14,"grid":{"kind":"ruled","step_px":64,"opacity":0.08},"vignette":0.18},"type":{"display":{"class":"grotesk-heavy","weight":800,"case":"none","tracking_em":-0.02,"line_height":1.02},"body":{"class":"neutral-sans","weight":600,"tracking_em":0},"scale":{"hero":112,"h1":82,"h2":56,"body":38,"caption":30},"emphasis":{"style":"marker","color_role":"highlight"},"kinetic":{"reveal":"line-mask-rise","unit":"word","stagger_ms":55}},"layout":{"grid":{"cols":6,"margin_px":68,"gutter_px":24},"safe":{"top":210,"bottom":340,"side":68},"compositions":["stack","split-v","card-float","full-bleed-type"],"card":{"radius":28,"shadow":"soft-long","border_px":2}},"motion":{"easing":{"enter":[0.16,1,0.3,1],"exit":[0.7,0,0.84,0],"settle":[0.34,1.3,0.64,1]},"durations_ms":{"enter":480,"exit":280,"hold_min":700},"camera":{"push_in_pct":6,"drift_px":12,"parallax_layers":3}},"transitions":{"mix":[{"type":"mask-wipe","dir":"up","dur_ms":380,"w":0.40},{"type":"slide-push","dir":"left","dur_ms":340,"w":0.25},{"type":"zoom-through","dur_ms":400,"w":0.20},{"type":"hard-cut","dur_ms":0,"w":0.15}],"no_repeat_within":2},"pacing":{"avg_shot_s":2.0,"p10":1.2,"p90":3.0,"pattern":[2.2,1.7,1.8,2.3,1.5],"snap":"word-start","hook_hold_s":2.6},"assets":{"icon_style":"line-2px","logo_treatment":"flat-on-card","device_frames":["phone-flat"],"chart_style":"bar-rounded"},"mood":{"music_energy":0.5,"bpm_range":[94,114]},"constraints":{"avoid":["neon-glow","emoji-flags"]}}',
    'builtin',
    1.0,
    'ready',
    1
);
