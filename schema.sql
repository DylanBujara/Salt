-- Salt Tabs waitlist (Cloudflare D1 / SQLite)
CREATE TABLE IF NOT EXISTS signups (
  id              INTEGER PRIMARY KEY AUTOINCREMENT,
  email           TEXT NOT NULL UNIQUE,
  name            TEXT,
  use_case        TEXT,
  current_product TEXT,
  price_point     TEXT,                   -- reaction to $7.99/10 tabs: yes | maybe | too_high
  tier            TEXT,                   -- pack they'd buy first: single | three | six | unsure (older rows: monthly | team)
  flavour_vote    TEXT,                   -- comma list: lemon_lime,grapefruit,watermelon
  consent         INTEGER DEFAULT 0,
  code            TEXT NOT NULL UNIQUE,   -- personal 20% founder code (also the referral code)
  referred_by     TEXT,                   -- code of whoever referred them
  source          TEXT,                   -- hero | join
  utm_source      TEXT,
  utm_medium      TEXT,
  utm_campaign    TEXT,
  country         TEXT,
  created_at      TEXT NOT NULL DEFAULT (datetime('now')),
  updated_at      TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE INDEX IF NOT EXISTS idx_signups_referred_by ON signups(referred_by);
CREATE INDEX IF NOT EXISTS idx_signups_created ON signups(created_at);

-- Contact page messages
CREATE TABLE IF NOT EXISTS contact_messages (
  id          INTEGER PRIMARY KEY AUTOINCREMENT,
  name        TEXT NOT NULL,
  email       TEXT NOT NULL,
  topic       TEXT NOT NULL,
  message     TEXT NOT NULL,
  emailed     INTEGER NOT NULL DEFAULT 0,  -- 1 once it was emailed to CONTACT_TO
  country     TEXT,
  created_at  TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE INDEX IF NOT EXISTS idx_contact_created ON contact_messages(created_at);
