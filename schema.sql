-- School events extracted from (fake) school emails.
-- Safe to re-run: psql school_calendar -f schema.sql

CREATE TABLE IF NOT EXISTS school_events (
    id              SERIAL PRIMARY KEY,
    title           TEXT NOT NULL,
    event_date      DATE NOT NULL,
    event_time      TIME,
    source_email_id TEXT NOT NULL,
    notes           TEXT,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (source_email_id, title, event_date)
);
