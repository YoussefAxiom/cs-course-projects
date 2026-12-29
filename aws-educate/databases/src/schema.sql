-- Four tables for a small training institute: who studies, what they study,
-- who is enrolled, and what they paid.
PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS payments;
DROP TABLE IF EXISTS enrolments;
DROP TABLE IF EXISTS courses;
DROP TABLE IF EXISTS students;

CREATE TABLE students (
    id          INTEGER PRIMARY KEY,
    full_name   TEXT    NOT NULL,
    email       TEXT    NOT NULL UNIQUE,
    joined_on   TEXT    NOT NULL
);

CREATE TABLE courses (
    id          INTEGER PRIMARY KEY,
    title       TEXT    NOT NULL,
    price_cents INTEGER NOT NULL CHECK (price_cents >= 0),
    seats       INTEGER NOT NULL CHECK (seats > 0)
);

CREATE TABLE enrolments (
    id          INTEGER PRIMARY KEY,
    student_id  INTEGER NOT NULL REFERENCES students(id),
    course_id   INTEGER NOT NULL REFERENCES courses(id),
    enrolled_on TEXT    NOT NULL,
    status      TEXT    NOT NULL CHECK (status IN ('active', 'cancelled', 'completed')),
    UNIQUE (student_id, course_id)
);

CREATE TABLE payments (
    id          INTEGER PRIMARY KEY,
    enrolment_id INTEGER NOT NULL REFERENCES enrolments(id),
    amount_cents INTEGER NOT NULL CHECK (amount_cents >= 0),
    paid_on     TEXT    NOT NULL
);

CREATE INDEX idx_enrolments_course ON enrolments(course_id);
CREATE INDEX idx_payments_enrolment ON payments(enrolment_id);
