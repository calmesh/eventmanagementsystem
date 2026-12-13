-- =====================================================================
-- Event Management System - Views
-- =====================================================================

USE event_management;

DROP VIEW IF EXISTS upcoming_events;
DROP VIEW IF EXISTS event_registration_summary;
DROP VIEW IF EXISTS event_feedback_summary;

-- ---------------------------------------------------------------------
-- upcoming_events: published events that haven't happened yet
-- ---------------------------------------------------------------------
CREATE VIEW upcoming_events AS
SELECT
    e.event_id,
    e.event_name,
    e.event_date,
    e.start_time,
    e.end_time,
    c.category_name,
    v.venue_name,
    v.location,
    e.capacity,
    (SELECT COUNT(*) FROM registrations r
      WHERE r.event_id = e.event_id AND r.status = 'REGISTERED') AS registered_count
FROM events e
JOIN categories c ON c.category_id = e.category_id
JOIN venues v ON v.venue_id = e.venue_id
WHERE e.status = 'PUBLISHED' AND e.event_date >= CURDATE();

-- ---------------------------------------------------------------------
-- event_registration_summary: registration counts and fill rate per event
-- ---------------------------------------------------------------------
CREATE VIEW event_registration_summary AS
SELECT
    e.event_id,
    e.event_name,
    e.capacity,
    COUNT(r.registration_id) AS total_registered,
    (e.capacity - COUNT(r.registration_id)) AS seats_available,
    ROUND(COUNT(r.registration_id) * 100.0 / e.capacity, 2) AS fill_percentage
FROM events e
LEFT JOIN registrations r ON r.event_id = e.event_id AND r.status = 'REGISTERED'
GROUP BY e.event_id, e.event_name, e.capacity;

-- ---------------------------------------------------------------------
-- event_feedback_summary: rating stats per event
-- ---------------------------------------------------------------------
CREATE VIEW event_feedback_summary AS
SELECT
    e.event_id,
    e.event_name,
    COUNT(f.feedback_id) AS total_feedback,
    ROUND(AVG(f.rating), 2) AS average_rating,
    MIN(f.rating) AS min_rating,
    MAX(f.rating) AS max_rating
FROM events e
LEFT JOIN feedback f ON f.event_id = e.event_id
GROUP BY e.event_id, e.event_name;

-- Example usage:
-- SELECT * FROM upcoming_events ORDER BY event_date;
-- SELECT * FROM event_registration_summary WHERE fill_percentage > 80;
-- SELECT * FROM event_feedback_summary WHERE average_rating >= 4;
