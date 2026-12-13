-- =====================================================================
-- Event Management System - Demonstration SQL Queries
-- Run these against the `event_management` database after loading
-- schema.sql and sample_data.sql. Grouped by DBMS concept for viva use.
-- =====================================================================

USE event_management;

-- ---------------------------------------------------------------------
-- 1. BASIC SELECT / WHERE / ORDER BY
-- ---------------------------------------------------------------------

-- All published events, soonest first
SELECT event_id, event_name, event_date, status
FROM events
WHERE status = 'PUBLISHED'
ORDER BY event_date ASC;

-- Events happening in a specific month
SELECT event_name, event_date
FROM events
WHERE event_date BETWEEN '2026-10-01' AND '2026-10-31';

-- ---------------------------------------------------------------------
-- 2. AGGREGATE FUNCTIONS: COUNT, SUM, AVG, MIN, MAX
-- ---------------------------------------------------------------------

-- Total number of events
SELECT COUNT(*) AS total_events FROM events;

-- Total registrations (active only)
SELECT COUNT(*) AS total_active_registrations
FROM registrations
WHERE status = 'REGISTERED';

-- Number of events per category (GROUP BY + COUNT)
SELECT c.category_name, COUNT(e.event_id) AS event_count
FROM categories c
LEFT JOIN events e ON e.category_id = c.category_id
GROUP BY c.category_name
ORDER BY event_count DESC;

-- Number of registrations per event
SELECT e.event_name, COUNT(r.registration_id) AS registration_count
FROM events e
LEFT JOIN registrations r ON r.event_id = e.event_id AND r.status = 'REGISTERED'
GROUP BY e.event_id, e.event_name
ORDER BY registration_count DESC;

-- Average, minimum, and maximum event rating overall
SELECT AVG(rating) AS avg_rating, MIN(rating) AS min_rating, MAX(rating) AS max_rating
FROM feedback;

-- Average rating per event
SELECT e.event_name, ROUND(AVG(f.rating), 2) AS avg_rating, COUNT(f.feedback_id) AS num_ratings
FROM events e
JOIN feedback f ON f.event_id = e.event_id
GROUP BY e.event_id, e.event_name
ORDER BY avg_rating DESC;

-- ---------------------------------------------------------------------
-- 3. HAVING (post-aggregation filtering)
-- ---------------------------------------------------------------------

-- Categories with more than 1 event
SELECT c.category_name, COUNT(e.event_id) AS event_count
FROM categories c
JOIN events e ON e.category_id = c.category_id
GROUP BY c.category_name
HAVING COUNT(e.event_id) > 1;

-- Events with an average rating of 4.5 or higher
SELECT e.event_name, ROUND(AVG(f.rating), 2) AS avg_rating
FROM events e
JOIN feedback f ON f.event_id = e.event_id
GROUP BY e.event_id, e.event_name
HAVING AVG(f.rating) >= 4.5;

-- ---------------------------------------------------------------------
-- 4. MOST POPULAR EVENT / EVENTS WITH NO REGISTRATIONS
-- ---------------------------------------------------------------------

-- Most popular event by registration count
SELECT e.event_name, COUNT(r.registration_id) AS registration_count
FROM events e
LEFT JOIN registrations r ON r.event_id = e.event_id AND r.status = 'REGISTERED'
GROUP BY e.event_id, e.event_name
ORDER BY registration_count DESC
LIMIT 1;

-- Events with no registrations at all
SELECT e.event_name
FROM events e
LEFT JOIN registrations r ON r.event_id = e.event_id
WHERE r.registration_id IS NULL;

-- Upcoming events (today or later, published)
SELECT event_name, event_date
FROM events
WHERE event_date >= CURDATE() AND status = 'PUBLISHED'
ORDER BY event_date;

-- ---------------------------------------------------------------------
-- 5. JOINS
-- ---------------------------------------------------------------------

-- INNER JOIN: participants registered for a particular event
SELECT u.name, u.email, r.registration_date
FROM registrations r
INNER JOIN users u ON u.user_id = r.participant_id
WHERE r.event_id = 1 AND r.status = 'REGISTERED';

-- LEFT JOIN: all venues with their event count (venues with 0 events still show)
SELECT v.venue_name, COUNT(e.event_id) AS event_count
FROM venues v
LEFT JOIN events e ON e.venue_id = v.venue_id
GROUP BY v.venue_name;

-- RIGHT JOIN: all events with their venue (same result set as an INNER
-- JOIN here because venue_id is NOT NULL on events, but demonstrates syntax)
SELECT e.event_name, v.venue_name
FROM venues v
RIGHT JOIN events e ON e.venue_id = v.venue_id;

-- FULL OUTER JOIN equivalent (MySQL has no native FULL OUTER JOIN):
-- categories with events UNION categories/events with no match either side
SELECT c.category_name, e.event_name
FROM categories c
LEFT JOIN events e ON e.category_id = c.category_id
UNION
SELECT c.category_name, e.event_name
FROM categories c
RIGHT JOIN events e ON e.category_id = c.category_id;

-- CROSS JOIN: every category paired with every venue (useful for
-- generating an "availability matrix" to plan future events)
SELECT c.category_name, v.venue_name
FROM categories c
CROSS JOIN venues v
LIMIT 20;

-- SELF JOIN: organizers who manage more than one event, pairing up
-- distinct event combinations run by the same organizer
SELECT DISTINCT e1.organizer_id, e1.event_name AS event_a, e2.event_name AS event_b
FROM events e1
JOIN events e2
  ON e1.organizer_id = e2.organizer_id
 AND e1.event_id < e2.event_id;

-- ---------------------------------------------------------------------
-- 6. SUBQUERIES
-- ---------------------------------------------------------------------

-- Participants who have never submitted feedback (subquery in WHERE)
SELECT name, email
FROM users
WHERE role = 'PARTICIPANT'
  AND user_id NOT IN (SELECT DISTINCT participant_id FROM feedback);

-- Events with above-average capacity (scalar subquery)
SELECT event_name, capacity
FROM events
WHERE capacity > (SELECT AVG(capacity) FROM events);

-- CORRELATED SUBQUERY: for each event, count its own registrations
SELECT e.event_name,
       (SELECT COUNT(*) FROM registrations r
         WHERE r.event_id = e.event_id AND r.status = 'REGISTERED') AS registration_count
FROM events e;

-- ---------------------------------------------------------------------
-- 7. UNION / UNION ALL
-- ---------------------------------------------------------------------

-- Combine upcoming and completed event names into a single result (UNION removes duplicates)
SELECT event_name, 'UPCOMING' AS bucket FROM events WHERE status = 'PUBLISHED'
UNION
SELECT event_name, 'COMPLETED' AS bucket FROM events WHERE status = 'COMPLETED';

-- UNION ALL keeps duplicates (here: every organizer + admin name, even if names repeat)
SELECT name FROM users WHERE role = 'ORGANIZER'
UNION ALL
SELECT name FROM users WHERE role = 'ADMIN';

-- ---------------------------------------------------------------------
-- 8. INTERSECT / EXCEPT equivalents
-- MySQL 8.0.31+ supports INTERSECT/EXCEPT natively. For older 8.0.x
-- versions, use the IN / NOT IN equivalents shown below (portable).
-- ---------------------------------------------------------------------

-- Participants who registered for event 1 AND event 2 (INTERSECT equivalent)
SELECT participant_id FROM registrations WHERE event_id = 1
INTERSECT
SELECT participant_id FROM registrations WHERE event_id = 2;
-- Portable equivalent:
-- SELECT DISTINCT r1.participant_id
-- FROM registrations r1
-- WHERE r1.event_id = 1
--   AND r1.participant_id IN (SELECT r2.participant_id FROM registrations r2 WHERE r2.event_id = 2);

-- Participants registered for event 1 but NOT event 2 (EXCEPT equivalent)
SELECT participant_id FROM registrations WHERE event_id = 1
EXCEPT
SELECT participant_id FROM registrations WHERE event_id = 2;
-- Portable equivalent:
-- SELECT DISTINCT r1.participant_id
-- FROM registrations r1
-- WHERE r1.event_id = 1
--   AND r1.participant_id NOT IN (SELECT r2.participant_id FROM registrations r2 WHERE r2.event_id = 2);

-- ---------------------------------------------------------------------
-- 9. ORGANIZER STATISTICS (multi-join + aggregate combination)
-- ---------------------------------------------------------------------

SELECT u.name AS organizer_name,
       COUNT(DISTINCT e.event_id) AS total_events,
       COUNT(DISTINCT r.registration_id) AS total_registrations,
       ROUND(AVG(f.rating), 2) AS avg_rating
FROM users u
LEFT JOIN events e ON e.organizer_id = u.user_id
LEFT JOIN registrations r ON r.event_id = e.event_id AND r.status = 'REGISTERED'
LEFT JOIN feedback f ON f.event_id = e.event_id
WHERE u.role = 'ORGANIZER'
GROUP BY u.user_id, u.name;
