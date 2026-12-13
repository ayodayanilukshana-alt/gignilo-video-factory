-- V19 Production Autopilot, Tracked /go/<code> Bio-Links & Click Analytics

CREATE TABLE IF NOT EXISTS vf_links (
    code TEXT PRIMARY KEY,
    slot_key TEXT NOT NULL,
    label TEXT NOT NULL,
    target_url TEXT NOT NULL,
    enabled INTEGER NOT NULL DEFAULT 1,
    updated_at TEXT NOT NULL DEFAULT (datetime('now'))
);

INSERT OR IGNORE INTO vf_links (code, slot_key, label, target_url) VALUES
('tt_lk_01', 'tt_lk',    'TikTok Sri Lanka AM -> GIGNILO Hub',   'https://t.me/GigniloBot'),
('tt_lk_02', 'tt_lk_pm', 'TikTok Sri Lanka PM -> GIGNILO Hub',   'https://t.me/GigniloBot'),
('yt_in_01', 'yt_in',    'YouTube Shorts India AM -> Bot/TG',    'https://t.me/GigniloBot'),
('yt_in_02', 'yt_in_pm', 'YouTube Shorts India PM -> Bot/TG',    'https://t.me/GigniloBot'),
('ig_in_01', 'ig_in',    'Instagram Reels India -> Bot/TG',      'https://t.me/GigniloBot'),
('yt_gl_01', 'yt_gl',    'YouTube Shorts Global -> Bot/TG',      'https://t.me/GigniloBot'),
('tt_gl_01', 'tt_gl',    'TikTok Global English -> Bot/TG',      'https://t.me/GigniloBot'),
('ig_gl_01', 'ig_gl',    'Instagram Reels Global -> Bot/TG',     'https://t.me/GigniloBot'),
('fb_lk_01', 'fb_page',  'Facebook Page Reel -> Bot/TG',         'https://t.me/GigniloBot'),
('fb_lk_02', 'fb_group', 'Facebook Group SL -> WA/TG Channels',  'https://t.me/GigniloBot'),
('wa_lk_01', 'wa_lk',    'WhatsApp Channel SL -> Bot/Channels',  'https://t.me/GigniloBot'),
('x_gl_01',  'x_gl',     'X Daily Thread -> Bot/TG',             'https://t.me/GigniloBot');

CREATE TABLE IF NOT EXISTS vf_link_clicks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT NOT NULL,
    country TEXT DEFAULT '',
    referrer TEXT DEFAULT '',
    user_agent TEXT DEFAULT '',
    clicked_at TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE INDEX IF NOT EXISTS idx_vf_clicks_code_date ON vf_link_clicks(code, clicked_at);

CREATE TABLE IF NOT EXISTS vf_daily_runs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    target_date TEXT NOT NULL,
    slate_mode TEXT NOT NULL,
    slots_ok TEXT NOT NULL DEFAULT '[]',
    slots_failed TEXT NOT NULL DEFAULT '[]',
    summary TEXT DEFAULT '',
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS vf_metrics (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    video_id INTEGER,
    slot_key TEXT NOT NULL,
    target_date TEXT NOT NULL,
    views INTEGER DEFAULT 0,
    avg_pct_viewed REAL DEFAULT 0,
    viewed_vs_swiped REAL DEFAULT 0,
    shares_or_sends INTEGER DEFAULT 0,
    saves INTEGER DEFAULT 0,
    link_taps INTEGER DEFAULT 0,
    recorded_at TEXT NOT NULL DEFAULT (datetime('now'))
);
