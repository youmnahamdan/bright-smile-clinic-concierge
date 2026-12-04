CREATE TABLE IF NOT EXISTS services (
    id       BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name_en  TEXT NOT NULL UNIQUE,
    name_ar  TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS slots (
    id          BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    start_time  TIMESTAMPTZ NOT NULL UNIQUE   -- a real point in time, stored in UTC
);

CREATE TABLE IF NOT EXISTS appointments (
    id            BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    code          TEXT NOT NULL UNIQUE,       -- booking code shown to the patient
    slot_id       BIGINT NOT NULL REFERENCES slots(id),
    service_id    BIGINT NOT NULL REFERENCES services(id),
    patient_name  TEXT NOT NULL,
    phone         TEXT NOT NULL,
    status        TEXT NOT NULL DEFAULT 'booked'
                  CHECK (status IN ('booked', 'cancelled')),
    created_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- The key rule: a slot can have only ONE active booking.
-- Cancelled rows are ignored, so a cancelled slot becomes free again.
CREATE UNIQUE INDEX IF NOT EXISTS one_active_booking_per_slot
    ON appointments (slot_id) WHERE status = 'booked';

-- Speeds up "find this person's bookings by phone".
CREATE INDEX IF NOT EXISTS idx_appointments_phone
    ON appointments (phone);


ALTER TABLE appointments ADD COLUMN IF NOT EXISTS email TEXT;
ALTER TABLE appointments ADD COLUMN IF NOT EXISTS notes TEXT NOT NULL DEFAULT '';