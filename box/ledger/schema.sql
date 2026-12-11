-- N4S ledger: kinds of data only, never values.
CREATE TABLE IF NOT EXISTS devices (
  id INTEGER PRIMARY KEY,
  label TEXT NOT NULL UNIQUE          -- name given by the user or the device address
);
CREATE TABLE IF NOT EXISTS collectors (
  id INTEGER PRIMARY KEY,
  name TEXT NOT NULL UNIQUE,          -- company or domain
  category TEXT NOT NULL              -- see data/collector_categories.json
);
CREATE TABLE IF NOT EXISTS contacts (   -- one row per device + collector
  device_id INTEGER NOT NULL REFERENCES devices(id),
  collector_id INTEGER NOT NULL REFERENCES collectors(id),
  first_seen TEXT NOT NULL,
  last_seen TEXT NOT NULL,
  bytes_out INTEGER NOT NULL DEFAULT 0,
  hits INTEGER NOT NULL DEFAULT 0,
  PRIMARY KEY (device_id, collector_id)
);
