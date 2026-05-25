CREATE TABLE IF NOT EXISTS data_source (
  id SERIAL PRIMARY KEY,
  name TEXT NOT NULL UNIQUE,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS raw_event (
  id BIGSERIAL PRIMARY KEY,
  source_name TEXT NOT NULL,
  event_type TEXT NOT NULL,
  entity_id TEXT,
  event_ts TIMESTAMPTZ,
  payload JSONB NOT NULL,
  payload_hash TEXT NOT NULL,
  collected_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  UNIQUE (source_name, payload_hash)
);

CREATE TABLE IF NOT EXISTS quality_metric (
  id BIGSERIAL PRIMARY KEY,
  source_name TEXT NOT NULL,
  metric_name TEXT NOT NULL,
  metric_value DOUBLE PRECISION NOT NULL,
  context JSONB,
  measured_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
