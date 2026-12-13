-- Phase A1: Network Slot Reset (Retires banned tt_in, adds yt_in, tt_gl, ig_in & multi-daily slots)
UPDATE vf_slots SET enabled = 0, label = 'TikTok India (Retired - Banned)' WHERE slot_key = 'tt_in';

INSERT OR REPLACE INTO vf_slots (slot_key, label, account, kind, region, lang, local_time, utc_time, link_code, enabled) VALUES
('wa_lk',    'WhatsApp Channel SL',     'GIGNILO WA',        'text',  'lk', 'si', '07:45', '02:15', 'wa_lk_01', 1),
('tt_lk',    'TikTok Sri Lanka (AM)',   '@gignilo.lk',       'video', 'lk', 'si', '08:00', '02:30', 'tt_lk_01', 1),
('tt_lk_pm', 'TikTok Sri Lanka (PM)',   '@gignilo.lk',       'video', 'lk', 'si', '19:00', '13:30', 'tt_lk_02', 1),
('tt_gl',    'TikTok Global (English)', '@gignilo.global',   'video', 'ww', 'en', '10:00', '04:30', 'tt_gl_01', 1),
('yt_in',    'YouTube Shorts India',    'GIGNILO India YT',  'video', 'in', 'hi', '12:00', '06:30', 'yt_in_01', 1),
('yt_in_pm', 'YouTube Shorts India PM', 'GIGNILO India YT',  'video', 'in', 'hi', '20:30', '15:00', 'yt_in_02', 1),
('ig_in',    'Instagram Reels India',   '@gignilo.in',       'video', 'in', 'hi', '18:30', '13:00', 'ig_in_01', 0),
('yt_gl',    'YouTube Shorts Global',   'GIGNILO YT',        'video', 'ww', 'en', '18:00', '12:30', 'yt_gl_01', 1),
('ig_gl',    'Instagram Reels Global',  '@gignilo',          'video', 'ww', 'en', '19:30', '14:00', 'ig_gl_01', 1),
('fb_page',  'Facebook Page Reel',      'GIGNILO Page',      'video', 'ww', 'en', '20:00', '14:30', 'fb_lk_01', 1),
('fb_group', 'Facebook Group SL',       'GIGNILO Earners SL','card',  'lk', 'si', '21:00', '15:30', 'fb_lk_02', 1),
('x_gl',     'X Daily Thread (Wave 2)', '@gignilo',          'text',  'ww', 'en', '21:30', '16:00', 'x_gl_01',  0);

-- Phase D metrics intake table ready early (additive & safe)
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
