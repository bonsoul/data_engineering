DROP TABLE IF EXISTS taxi_zones;

CREATE TABLE taxi_zones (
    location_id  INTEGER PRIMARY KEY,
    borough      TEXT,
    zone         TEXT,
    service_zone TEXT
);

\copy taxi_zones FROM '/tmp/taxi_zone_lookup.csv' WITH (FORMAT csv, HEADER true)