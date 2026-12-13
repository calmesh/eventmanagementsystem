-- =====================================================================
-- Event Management System - Database Schema
-- Target: MySQL 8.0+
-- =====================================================================

CREATE DATABASE IF NOT EXISTS event_management
    CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE event_management;

SET FOREIGN_KEY_CHECKS = 0;

DROP TABLE IF EXISTS feedback;
DROP TABLE IF EXISTS attendance;
DROP TABLE IF EXISTS schedules;
DROP TABLE IF EXISTS registrations;
DROP TABLE IF EXISTS events;
DROP TABLE IF EXISTS venues;
DROP TABLE IF EXISTS categories;
DROP TABLE IF EXISTS users;

SET FOREIGN_KEY_CHECKS = 1;

-- ---------------------------------------------------------------------
-- USERS
-- ---------------------------------------------------------------------
CREATE TABLE users (
    user_id        INT AUTO_INCREMENT PRIMARY KEY,
    name            VARCHAR(120)  NOT NULL,
    email           VARCHAR(150)  NOT NULL,
    password_hash   VARCHAR(255)  NOT NULL,
    phone           VARCHAR(20)   NULL,
    role            ENUM('ADMIN','ORGANIZER','PARTICIPANT') NOT NULL,
    status          ENUM('ACTIVE','INACTIVE') NOT NULL DEFAULT 'ACTIVE',
    created_at      DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at      DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT uq_users_email UNIQUE (email)
) ENGINE=InnoDB;

CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_role ON users(role);

-- ---------------------------------------------------------------------
-- CATEGORIES
-- ---------------------------------------------------------------------
CREATE TABLE categories (
    category_id     INT AUTO_INCREMENT PRIMARY KEY,
    category_name   VARCHAR(100) NOT NULL,
    description     TEXT NULL,
    created_at      DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT uq_categories_name UNIQUE (category_name)
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- VENUES
-- ---------------------------------------------------------------------
CREATE TABLE venues (
    venue_id            INT AUTO_INCREMENT PRIMARY KEY,
    venue_name          VARCHAR(150) NOT NULL,
    location            VARCHAR(255) NOT NULL,
    capacity            INT NOT NULL,
    availability_status ENUM('AVAILABLE','UNAVAILABLE') NOT NULL DEFAULT 'AVAILABLE',
    created_at          DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT ck_venue_capacity_positive CHECK (capacity > 0)
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- EVENTS
-- ---------------------------------------------------------------------
CREATE TABLE events (
    event_id        INT AUTO_INCREMENT PRIMARY KEY,
    event_name      VARCHAR(200) NOT NULL,
    description     TEXT NULL,
    event_date      DATE NOT NULL,
    start_time      TIME NOT NULL,
    end_time        TIME NOT NULL,
    capacity        INT NOT NULL,
    organizer_id    INT NOT NULL,
    venue_id        INT NOT NULL,
    category_id     INT NOT NULL,
    status          ENUM('DRAFT','PUBLISHED','CANCELLED','COMPLETED') NOT NULL DEFAULT 'DRAFT',
    created_at      DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at      DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT fk_events_organizer FOREIGN KEY (organizer_id) REFERENCES users(user_id) ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT fk_events_venue     FOREIGN KEY (venue_id)     REFERENCES venues(venue_id) ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT fk_events_category  FOREIGN KEY (category_id)  REFERENCES categories(category_id) ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT ck_event_capacity_positive CHECK (capacity > 0),
    CONSTRAINT ck_event_end_after_start CHECK (end_time > start_time)
) ENGINE=InnoDB;

CREATE INDEX idx_events_date ON events(event_date);
CREATE INDEX idx_events_category ON events(category_id);
CREATE INDEX idx_events_venue ON events(venue_id);
CREATE INDEX idx_events_organizer ON events(organizer_id);
CREATE INDEX idx_events_status ON events(status);

-- ---------------------------------------------------------------------
-- REGISTRATIONS
-- ---------------------------------------------------------------------
CREATE TABLE registrations (
    registration_id     INT AUTO_INCREMENT PRIMARY KEY,
    participant_id      INT NOT NULL,
    event_id            INT NOT NULL,
    registration_date   DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    status              ENUM('REGISTERED','CANCELLED') NOT NULL DEFAULT 'REGISTERED',
    CONSTRAINT fk_registrations_participant FOREIGN KEY (participant_id) REFERENCES users(user_id) ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT fk_registrations_event FOREIGN KEY (event_id) REFERENCES events(event_id) ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT uq_participant_event UNIQUE (participant_id, event_id)
) ENGINE=InnoDB;

CREATE INDEX idx_registrations_event ON registrations(event_id);
CREATE INDEX idx_registrations_participant ON registrations(participant_id);

-- ---------------------------------------------------------------------
-- SCHEDULES
-- ---------------------------------------------------------------------
CREATE TABLE schedules (
    schedule_id     INT AUTO_INCREMENT PRIMARY KEY,
    event_id        INT NOT NULL,
    activity_name   VARCHAR(150) NOT NULL,
    description     TEXT NULL,
    start_time      TIME NOT NULL,
    end_time        TIME NOT NULL,
    CONSTRAINT fk_schedules_event FOREIGN KEY (event_id) REFERENCES events(event_id) ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT ck_schedule_end_after_start CHECK (end_time > start_time)
) ENGINE=InnoDB;

CREATE INDEX idx_schedules_event ON schedules(event_id);

-- ---------------------------------------------------------------------
-- ATTENDANCE
-- ---------------------------------------------------------------------
CREATE TABLE attendance (
    attendance_id       INT AUTO_INCREMENT PRIMARY KEY,
    registration_id     INT NOT NULL,
    attendance_status   ENUM('PRESENT','ABSENT') NOT NULL,
    marked_at           DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT fk_attendance_registration FOREIGN KEY (registration_id) REFERENCES registrations(registration_id) ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT uq_attendance_registration UNIQUE (registration_id)
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- FEEDBACK
-- ---------------------------------------------------------------------
CREATE TABLE feedback (
    feedback_id     INT AUTO_INCREMENT PRIMARY KEY,
    participant_id  INT NOT NULL,
    event_id        INT NOT NULL,
    rating          INT NOT NULL,
    comment         TEXT NULL,
    submitted_at    DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_feedback_participant FOREIGN KEY (participant_id) REFERENCES users(user_id) ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT fk_feedback_event FOREIGN KEY (event_id) REFERENCES events(event_id) ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT ck_feedback_rating_range CHECK (rating BETWEEN 1 AND 5),
    CONSTRAINT uq_feedback_participant_event UNIQUE (participant_id, event_id)
) ENGINE=InnoDB;

CREATE INDEX idx_feedback_event ON feedback(event_id);
