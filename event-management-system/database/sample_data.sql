-- =====================================================================
-- Event Management System - Sample Data
-- Passwords are pre-hashed with Werkzeug's generate_password_hash().
-- Demo password for ALL sample accounts below is:  Demo@1234
-- =====================================================================

USE event_management;

SET FOREIGN_KEY_CHECKS = 0;
TRUNCATE TABLE feedback;
TRUNCATE TABLE attendance;
TRUNCATE TABLE schedules;
TRUNCATE TABLE registrations;
TRUNCATE TABLE events;
TRUNCATE TABLE venues;
TRUNCATE TABLE categories;
TRUNCATE TABLE users;
SET FOREIGN_KEY_CHECKS = 1;

-- ---------------------------------------------------------------------
-- USERS  (password hash below = Demo@1234, generated with Werkzeug scrypt)
-- ---------------------------------------------------------------------
SET @pwhash = 'scrypt:32768:8:1$E6lzr7AgOzUaSKV5$581d36acbecec38444d2488071f9f1b622559c30239c655dcea33ad3472df36ca8f90b81e60afd610605c74ae5b578b12812919dcb60c1ffe90383e544068217';

INSERT INTO users (user_id, name, email, password_hash, phone, role, status) VALUES
(1, 'Ava Sharma',      'admin@example.com',       @pwhash, '+91-9000000001', 'ADMIN',       'ACTIVE'),
(2, 'Rohan Mehta',      'organizer@example.com',   @pwhash, '+91-9000000002', 'ORGANIZER',   'ACTIVE'),
(3, 'Priya Nair',       'organizer2@example.com',  @pwhash, '+91-9000000003', 'ORGANIZER',   'ACTIVE'),
(4, 'Karthik Iyer',     'organizer3@example.com',  @pwhash, '+91-9000000004', 'ORGANIZER',   'ACTIVE'),
(5, 'participant@example.com', 'participant@example.com', @pwhash, '+91-9000000005', 'PARTICIPANT', 'ACTIVE');

-- Fix name for row 5 (email accidentally used as name above); corrected here for clarity
UPDATE users SET name = 'Diya Kapoor' WHERE user_id = 5;

INSERT INTO users (user_id, name, email, password_hash, phone, role, status) VALUES
(6,  'Arjun Verma',     'arjun.verma@example.com',    @pwhash, '+91-9000000006', 'PARTICIPANT', 'ACTIVE'),
(7,  'Sneha Reddy',      'sneha.reddy@example.com',    @pwhash, '+91-9000000007', 'PARTICIPANT', 'ACTIVE'),
(8,  'Vikram Singh',     'vikram.singh@example.com',   @pwhash, '+91-9000000008', 'PARTICIPANT', 'ACTIVE'),
(9,  'Meera Pillai',     'meera.pillai@example.com',   @pwhash, '+91-9000000009', 'PARTICIPANT', 'ACTIVE'),
(10, 'Aditya Rao',       'aditya.rao@example.com',     @pwhash, '+91-9000000010', 'PARTICIPANT', 'ACTIVE'),
(11, 'Kavya Menon',      'kavya.menon@example.com',    @pwhash, '+91-9000000011', 'PARTICIPANT', 'ACTIVE'),
(12, 'Rahul Gupta',      'rahul.gupta@example.com',    @pwhash, '+91-9000000012', 'PARTICIPANT', 'ACTIVE'),
(13, 'Ishita Bose',      'ishita.bose@example.com',    @pwhash, '+91-9000000013', 'PARTICIPANT', 'ACTIVE'),
(14, 'Farhan Ali',       'farhan.ali@example.com',     @pwhash, '+91-9000000014', 'PARTICIPANT', 'ACTIVE');

-- ---------------------------------------------------------------------
-- CATEGORIES
-- ---------------------------------------------------------------------
INSERT INTO categories (category_id, category_name, description) VALUES
(1, 'Technical',   'Hackathons, coding contests, and tech talks'),
(2, 'Cultural',    'Music, dance, drama, and art events'),
(3, 'Sports',      'Indoor and outdoor sporting events'),
(4, 'Workshop',    'Hands-on skill-building sessions'),
(5, 'Seminar',     'Guest lectures and knowledge-sharing sessions');

-- ---------------------------------------------------------------------
-- VENUES
-- ---------------------------------------------------------------------
INSERT INTO venues (venue_id, venue_name, location, capacity, availability_status) VALUES
(1, 'Main Auditorium',      'Block A, Ground Floor', 300, 'AVAILABLE'),
(2, 'Seminar Hall 1',       'Block B, First Floor',  120, 'AVAILABLE'),
(3, 'Open Air Theatre',     'Central Lawn',           500, 'AVAILABLE'),
(4, 'Computer Lab 3',       'Block C, Second Floor',   60, 'AVAILABLE'),
(5, 'Sports Complex',       'Near East Gate',         200, 'AVAILABLE');

-- ---------------------------------------------------------------------
-- EVENTS (mix of past/completed and upcoming/published events)
-- ---------------------------------------------------------------------
INSERT INTO events (event_id, event_name, description, event_date, start_time, end_time, capacity, organizer_id, venue_id, category_id, status) VALUES
(1, 'CodeSprint Hackathon 2026', '24-hour hackathon for building real-world web applications.', '2026-10-15', '09:00:00', '18:00:00', 100, 2, 4, 1, 'PUBLISHED'),
(2, 'Annual Cultural Fest',       'A celebration of music, dance, and drama performances.',       '2026-11-05', '17:00:00', '21:00:00', 400, 3, 3, 2, 'PUBLISHED'),
(3, 'Inter-College Basketball Cup','Knockout basketball tournament between college teams.',       '2026-10-25', '08:00:00', '17:00:00', 150, 4, 5, 3, 'PUBLISHED'),
(4, 'AI & Machine Learning Workshop','Hands-on workshop covering ML fundamentals with Python.',    '2026-09-20', '10:00:00', '16:00:00',  60, 2, 4, 4, 'PUBLISHED'),
(5, 'Guest Lecture: Future of Databases','Industry expert talk on modern database systems.',       '2026-09-18', '14:00:00', '16:00:00', 120, 3, 2, 5, 'PUBLISHED'),
(6, 'Web Development Bootcamp',    'Two-day intensive bootcamp on full-stack web development.',    '2026-12-01', '09:30:00', '17:30:00',  80, 2, 4, 4, 'DRAFT'),
(7, 'Spring Music Night',          'An evening of live music performances by student bands.',      '2026-08-10', '18:00:00', '21:00:00', 300, 3, 3, 2, 'COMPLETED'),
(8, 'Database Design Seminar',     'Seminar on normalization, indexing, and query optimization.',  '2026-08-05', '11:00:00', '13:00:00', 100, 4, 2, 5, 'COMPLETED'),
(9, 'Cricket Championship',        'Annual inter-department cricket championship.',                '2026-11-20', '08:00:00', '18:00:00', 200, 4, 5, 3, 'PUBLISHED'),
(10, 'Robotics Expo',              'Showcase of student robotics projects and live demos.',        '2026-12-10', '10:00:00', '15:00:00', 100, 2, 1, 1, 'PUBLISHED');

-- ---------------------------------------------------------------------
-- SCHEDULES
-- ---------------------------------------------------------------------
INSERT INTO schedules (event_id, activity_name, description, start_time, end_time) VALUES
(1, 'Opening Ceremony',   'Welcome address and rules briefing',        '09:00:00', '09:30:00'),
(1, 'Hacking Begins',     'Teams start building their projects',       '09:30:00', '17:00:00'),
(1, 'Judging & Demos',    'Teams present their projects to judges',    '17:00:00', '18:00:00'),
(2, 'Dance Performances', 'Group and solo dance acts',                 '17:00:00', '18:30:00'),
(2, 'Music Performances', 'Live band performances',                    '18:30:00', '21:00:00'),
(4, 'Introduction to ML', 'Basics of supervised and unsupervised learning', '10:00:00', '12:00:00'),
(4, 'Hands-on Lab',       'Building a model using scikit-learn',       '13:00:00', '16:00:00');

-- ---------------------------------------------------------------------
-- REGISTRATIONS
-- ---------------------------------------------------------------------
INSERT INTO registrations (participant_id, event_id, status) VALUES
(5, 1, 'REGISTERED'),
(6, 1, 'REGISTERED'),
(7, 1, 'REGISTERED'),
(8, 1, 'REGISTERED'),
(5, 2, 'REGISTERED'),
(9, 2, 'REGISTERED'),
(10, 2, 'REGISTERED'),
(6, 3, 'REGISTERED'),
(11, 3, 'REGISTERED'),
(12, 4, 'REGISTERED'),
(13, 4, 'REGISTERED'),
(14, 4, 'REGISTERED'),
(5, 5, 'REGISTERED'),
(6, 5, 'REGISTERED'),
(7, 7, 'REGISTERED'),
(8, 7, 'REGISTERED'),
(9, 7, 'REGISTERED'),
(10, 8, 'REGISTERED'),
(11, 8, 'REGISTERED'),
(12, 9, 'REGISTERED'),
(13, 9, 'REGISTERED'),
(5, 9, 'CANCELLED');

-- ---------------------------------------------------------------------
-- ATTENDANCE (only for completed events: 7 and 8)
-- ---------------------------------------------------------------------
INSERT INTO attendance (registration_id, attendance_status)
SELECT registration_id, 'PRESENT' FROM registrations WHERE event_id = 7 AND participant_id IN (7, 8);

INSERT INTO attendance (registration_id, attendance_status)
SELECT registration_id, 'ABSENT' FROM registrations WHERE event_id = 7 AND participant_id = 9;

INSERT INTO attendance (registration_id, attendance_status)
SELECT registration_id, 'PRESENT' FROM registrations WHERE event_id = 8 AND participant_id IN (10, 11);

-- ---------------------------------------------------------------------
-- FEEDBACK (only for completed events: 7 and 8)
-- ---------------------------------------------------------------------
INSERT INTO feedback (participant_id, event_id, rating, comment) VALUES
(7, 7, 5, 'Amazing lineup of bands, really well organized!'),
(8, 7, 4, 'Great event overall, sound quality could be better.'),
(10, 8, 5, 'Very insightful seminar on database internals.'),
(11, 8, 4, 'Good content, would have liked more Q&A time.');
