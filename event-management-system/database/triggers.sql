-- =====================================================================
-- Event Management System - Triggers
-- Note: capacity/duplicate/rating enforcement is primarily done through
-- CHECK/UNIQUE constraints and application-level transactions (see
-- routes/events.py). The triggers below add defense-in-depth logging
-- and demonstrate BEFORE/AFTER INSERT/UPDATE/DELETE usage meaningfully,
-- without duplicating business logic that already lives in the schema.
-- =====================================================================

USE event_management;

DELIMITER //

-- ---------------------------------------------------------------------
-- Prevent registering for an event that has already reached capacity.
-- This is a safety net in addition to the application-level transaction
-- with row locking (see events.register_for_event in routes/events.py).
-- ---------------------------------------------------------------------
DROP TRIGGER IF EXISTS trg_registrations_before_insert //
CREATE TRIGGER trg_registrations_before_insert
BEFORE INSERT ON registrations
FOR EACH ROW
BEGIN
    DECLARE v_capacity INT;
    DECLARE v_registered INT;

    IF NEW.status = 'REGISTERED' THEN
        SELECT capacity INTO v_capacity FROM events WHERE event_id = NEW.event_id;

        SELECT COUNT(*) INTO v_registered
        FROM registrations
        WHERE event_id = NEW.event_id AND status = 'REGISTERED';

        IF v_registered >= v_capacity THEN
            SIGNAL SQLSTATE '45000'
                SET MESSAGE_TEXT = 'Cannot register: event has reached full capacity.';
        END IF;
    END IF;
END //

-- ---------------------------------------------------------------------
-- Prevent re-activating a registration (via UPDATE) past capacity.
-- ---------------------------------------------------------------------
DROP TRIGGER IF EXISTS trg_registrations_before_update //
CREATE TRIGGER trg_registrations_before_update
BEFORE UPDATE ON registrations
FOR EACH ROW
BEGIN
    DECLARE v_capacity INT;
    DECLARE v_registered INT;

    IF NEW.status = 'REGISTERED' AND OLD.status <> 'REGISTERED' THEN
        SELECT capacity INTO v_capacity FROM events WHERE event_id = NEW.event_id;

        SELECT COUNT(*) INTO v_registered
        FROM registrations
        WHERE event_id = NEW.event_id AND status = 'REGISTERED';

        IF v_registered >= v_capacity THEN
            SIGNAL SQLSTATE '45000'
                SET MESSAGE_TEXT = 'Cannot re-register: event has reached full capacity.';
        END IF;
    END IF;
END //

-- ---------------------------------------------------------------------
-- Automatically mark an event as COMPLETED once its date has passed
-- and it was PUBLISHED. Runs opportunistically whenever any event row
-- is updated (keeps event lifecycle data consistent).
-- ---------------------------------------------------------------------
DROP TRIGGER IF EXISTS trg_events_before_update //
CREATE TRIGGER trg_events_before_update
BEFORE UPDATE ON events
FOR EACH ROW
BEGIN
    IF OLD.status = 'PUBLISHED' AND NEW.status = 'PUBLISHED' AND NEW.event_date < CURDATE() THEN
        SET NEW.status = 'COMPLETED';
    END IF;
END //

-- ---------------------------------------------------------------------
-- Prevent feedback being left with an out-of-range rating even if a
-- future schema migration ever loosens the CHECK constraint.
-- ---------------------------------------------------------------------
DROP TRIGGER IF EXISTS trg_feedback_before_insert //
CREATE TRIGGER trg_feedback_before_insert
BEFORE INSERT ON feedback
FOR EACH ROW
BEGIN
    IF NEW.rating < 1 OR NEW.rating > 5 THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Rating must be between 1 and 5.';
    END IF;
END //

DELIMITER ;
