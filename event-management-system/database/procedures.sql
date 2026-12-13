-- =====================================================================
-- Event Management System - Stored Procedures and Functions
-- =====================================================================

USE event_management;

DELIMITER //

-- ---------------------------------------------------------------------
-- FUNCTION: get_available_seats(event_id)
-- Returns the number of free seats remaining for an event.
-- ---------------------------------------------------------------------
DROP FUNCTION IF EXISTS get_available_seats //
CREATE FUNCTION get_available_seats(p_event_id INT)
RETURNS INT
DETERMINISTIC
READS SQL DATA
BEGIN
    DECLARE v_capacity INT DEFAULT 0;
    DECLARE v_registered INT DEFAULT 0;

    SELECT capacity INTO v_capacity FROM events WHERE event_id = p_event_id;
    SELECT COUNT(*) INTO v_registered FROM registrations
      WHERE event_id = p_event_id AND status = 'REGISTERED';

    RETURN GREATEST(v_capacity - v_registered, 0);
END //

-- ---------------------------------------------------------------------
-- FUNCTION: get_average_event_rating(event_id)
-- Returns the average feedback rating for an event, or NULL if none.
-- ---------------------------------------------------------------------
DROP FUNCTION IF EXISTS get_average_event_rating //
CREATE FUNCTION get_average_event_rating(p_event_id INT)
RETURNS DECIMAL(3,2)
DETERMINISTIC
READS SQL DATA
BEGIN
    DECLARE v_avg DECIMAL(3,2);
    SELECT ROUND(AVG(rating), 2) INTO v_avg FROM feedback WHERE event_id = p_event_id;
    RETURN v_avg;
END //

-- ---------------------------------------------------------------------
-- PROCEDURE: get_event_registration_count(event_id)
-- Returns the active registration count for a given event.
-- ---------------------------------------------------------------------
DROP PROCEDURE IF EXISTS get_event_registration_count //
CREATE PROCEDURE get_event_registration_count(IN p_event_id INT)
BEGIN
    SELECT COUNT(*) AS registration_count
    FROM registrations
    WHERE event_id = p_event_id AND status = 'REGISTERED';
END //

-- ---------------------------------------------------------------------
-- PROCEDURE: get_participant_events(participant_id)
-- Returns every event a participant has registered for, with status.
-- ---------------------------------------------------------------------
DROP PROCEDURE IF EXISTS get_participant_events //
CREATE PROCEDURE get_participant_events(IN p_participant_id INT)
BEGIN
    SELECT e.event_id, e.event_name, e.event_date, r.status AS registration_status
    FROM registrations r
    JOIN events e ON e.event_id = r.event_id
    WHERE r.participant_id = p_participant_id
    ORDER BY e.event_date DESC;
END //

-- ---------------------------------------------------------------------
-- PROCEDURE: get_organizer_statistics(organizer_id)
-- Returns summary statistics for everything an organizer manages.
-- ---------------------------------------------------------------------
DROP PROCEDURE IF EXISTS get_organizer_statistics //
CREATE PROCEDURE get_organizer_statistics(IN p_organizer_id INT)
BEGIN
    SELECT
        COUNT(DISTINCT e.event_id)                                   AS total_events,
        COUNT(DISTINCT CASE WHEN e.status = 'PUBLISHED' AND e.event_date >= CURDATE()
                             THEN e.event_id END)                     AS upcoming_events,
        COUNT(DISTINCT r.registration_id)                             AS total_registrations,
        COUNT(DISTINCT r.participant_id)                              AS unique_participants,
        ROUND(AVG(f.rating), 2)                                       AS average_rating
    FROM events e
    LEFT JOIN registrations r ON r.event_id = e.event_id AND r.status = 'REGISTERED'
    LEFT JOIN feedback f ON f.event_id = e.event_id
    WHERE e.organizer_id = p_organizer_id;
END //

DELIMITER ;

-- Example usage:
-- SELECT get_available_seats(1);
-- SELECT get_average_event_rating(7);
-- CALL get_event_registration_count(1);
-- CALL get_participant_events(5);
-- CALL get_organizer_statistics(2);
