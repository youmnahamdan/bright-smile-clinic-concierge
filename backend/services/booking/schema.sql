CREATE TABLE IF NOT EXISTS services (
    id       BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name_en  TEXT NOT NULL UNIQUE,
    name_ar  TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS slots (
    id          BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    start_time  TIMESTAMPTZ NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS patients (
    id          BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name        TEXT NOT NULL,
    email       TEXT,
    phone       TEXT NOT NULL UNIQUE,      -- one patient row per phone number
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS appointments (
    id          BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    code        TEXT NOT NULL UNIQUE,
    slot_id     BIGINT NOT NULL REFERENCES slots(id),
    service_id  BIGINT NOT NULL REFERENCES services(id),
    patient_id  BIGINT NOT NULL REFERENCES patients(id),
    notes       TEXT NOT NULL DEFAULT '',  -- per visit, so it stays here
    status      TEXT NOT NULL DEFAULT 'booked'
                CHECK (status IN ('booked', 'cancelled')),
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE UNIQUE INDEX IF NOT EXISTS one_active_booking_per_slot
    ON appointments (slot_id) WHERE status = 'booked';

CREATE INDEX IF NOT EXISTS idx_appointments_patient
    ON appointments (patient_id);