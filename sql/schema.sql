CREATE TABLE dim_date (
    date_id INTEGER PRIMARY KEY,
    date TEXT NOT NULL UNIQUE,
    year INTEGER,
    month INTEGER,
    week_start TEXT
);

CREATE TABLE dim_sensor (
    sensor_id INTEGER PRIMARY KEY,
    sensor_name TEXT NOT NULL UNIQUE,
    missing_share REAL
);

CREATE TABLE fact_test_result (
    unit_id INTEGER PRIMARY KEY,
    date_id INTEGER NOT NULL REFERENCES dim_date(date_id),
    test_time TEXT NOT NULL,
    label INTEGER NOT NULL CHECK (label IN (-1, 1)),
    passed INTEGER NOT NULL CHECK (passed IN (0, 1)),
    outlier_sensors INTEGER
);

CREATE TABLE fact_measurement (
    unit_id INTEGER NOT NULL REFERENCES fact_test_result(unit_id),
    sensor_id INTEGER NOT NULL REFERENCES dim_sensor(sensor_id),
    date_id INTEGER NOT NULL REFERENCES dim_date(date_id),
    value REAL,
    PRIMARY KEY (unit_id, sensor_id)
);