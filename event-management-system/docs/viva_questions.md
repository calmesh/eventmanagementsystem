# Viva / Review Questions — Event Management System

### Q1. What is a DBMS, and why did you use MySQL for this project?
A DBMS is software that stores, organizes, and manages access to data
with guarantees like consistency and concurrency control. This project
uses MySQL because it's a mature, widely-taught relational DBMS that
supports transactions, foreign keys, triggers, views, and stored
procedures — all of which this project demonstrates.

### Q2. Describe the ER model of this system.
Core entities are User, Category, Venue, Event, Registration,
Schedule, Attendance, and Feedback. Users (as Organizers) create
Events; Events belong to a Category and are held at a Venue. Users (as
Participants) register for Events via the Registration entity (a
many-to-many resolved with an associative table), each Registration
can have one Attendance record, and Participants can leave one
Feedback per Event. Full detail is in `docs/er_diagram.md`.

### Q3. What are entities, attributes, and relationships? Give examples from your project.
An entity is a real-world object with independent existence (e.g.
`Event`). Attributes describe it (e.g. `event_name`, `capacity`).
Relationships connect entities (e.g. an Organizer "organizes" an
Event).

### Q4. Explain cardinality and participation constraints in your schema.
Cardinality describes how many instances of one entity relate to
another (e.g. one Venue hosts many Events → 1:N). Participation
describes whether every instance of an entity must take part in the
relationship (total) or not (partial) — e.g. every Event must have an
Organizer (total participation on Event), but not every User organizes
an event (partial participation on User).

### Q5. What types of keys are used in this database?
- **Primary Key**: e.g. `user_id`, `event_id` — uniquely identifies a row.
- **Foreign Key**: e.g. `events.organizer_id` referencing `users.user_id`.
- **Candidate/Unique Key**: e.g. `users.email`,
  `(participant_id, event_id)` in registrations and feedback.
- **Composite Key** (enforced as UNIQUE, not PK): `(participant_id, event_id)`.

### Q6. What is normalization? Which normal form is your database in?
Normalization is the process of organizing tables to reduce data
redundancy and avoid update/insertion/deletion anomalies. This
database is designed to satisfy 1NF, 2NF, 3NF, and BCNF — see
`docs/database_schema.md` for the full analysis with justifications
for each table.

### Q7. Give an example of an anomaly your design avoids.
If category names were stored directly on every `events` row instead
of referenced via `category_id`, renaming a category would require
updating every event row (update anomaly) and risk inconsistent
spellings. By normalizing categories into their own table, the name is
stored once.

### Q8. What SQL constraints does your schema enforce, and why?
`UNIQUE(participant_id, event_id)` on registrations and feedback
prevents duplicate registration/feedback. `CHECK(rating BETWEEN 1 AND
5)` keeps feedback valid at the database level even if application
validation is bypassed. `CHECK(capacity > 0)` and `CHECK(end_time >
start_time)` protect event/venue/schedule data integrity. Foreign keys
maintain referential integrity between related tables.

### Q9. Explain the difference between DDL, DML, and DQL, with examples from your project.
- **DDL** (structure): `CREATE TABLE events (...)` in `schema.sql`.
- **DML** (data changes): `INSERT INTO registrations ...`, `UPDATE
  events SET status = 'CANCELLED' ...`, `DELETE FROM users WHERE ...`.
- **DQL** (querying): `SELECT * FROM upcoming_events;` and the
  SQLAlchemy `.query()` calls throughout `routes/*.py`.

### Q10. What types of joins have you used, and where?
INNER JOIN (e.g. registrations joined to users to list participants of
an event), LEFT JOIN (e.g. all venues with their event count, even
venues with zero events), RIGHT JOIN, a UNION-based FULL OUTER JOIN
equivalent (MySQL lacks native FULL OUTER JOIN), CROSS JOIN
(category/venue combination matrix), and a SELF JOIN (pairing events
run by the same organizer). See `database/queries.sql` Section 5.

### Q11. What is a subquery? Give a correlated and a non-correlated example from your project.
A subquery is a query nested inside another. Non-correlated example:
finding events with capacity above the overall average capacity
(`WHERE capacity > (SELECT AVG(capacity) FROM events)`). Correlated
example: computing each event's own registration count inline in the
SELECT list, where the inner query references the outer query's
`event_id`.

### Q12. What is a view, and why did you create views instead of just writing the queries each time?
A view is a saved, named query that behaves like a virtual table. This
project defines `upcoming_events`, `event_registration_summary`, and
`event_feedback_summary` so that common, moderately complex
aggregations (like fill percentage or average rating) don't need to be
rewritten everywhere they're needed, and stay consistent.

### Q13. What is a transaction? Explain how you used one for registration.
A transaction is a group of database operations executed as a single
unit — either all succeed (commit) or none do (rollback). In
`routes/events.py::register_for_event`, checking capacity and creating
the registration row happen inside one transaction with a row lock on
the event, so a concurrent registration attempt can't read a stale
seat count and cause overbooking.

### Q14. Explain ACID properties with a real example from your project.
- **Atomicity**: if the registration insert fails after the capacity
  check passes, the whole operation rolls back — no half-completed
  state.
- **Consistency**: the `UNIQUE(participant_id, event_id)` and
  `capacity > 0` constraints ensure the database never enters an
  invalid state.
- **Isolation**: `SELECT ... FOR UPDATE` locks the event row so a
  second concurrent transaction waits until the first commits.
- **Durability**: once `db.session.commit()` succeeds, MySQL's InnoDB
  engine guarantees the change survives a crash (via its redo log).

### Q15. How do you prevent overbooking under concurrent registrations?
By combining a database-level `UNIQUE` constraint (structural
protection) with an application-level transaction that locks the
event row (`with_for_update()`) before re-checking the current
registration count against capacity — so two simultaneous requests for
the last seat can't both succeed.

### Q16. What are triggers? Give an example from your project and explain why it's not redundant with your application logic.
A trigger is a stored procedure MySQL runs automatically in response
to an INSERT/UPDATE/DELETE. This project's `trg_registrations_before_insert`
trigger re-validates capacity at the database layer, as defense in
depth — protecting data integrity even if a client bypasses the Flask
application entirely (e.g. a direct SQL script or a different app).

### Q17. What are stored procedures and functions? Why use them?
Stored procedures/functions are precompiled SQL routines stored in the
database. `get_available_seats(event_id)` and
`get_average_event_rating(event_id)` (functions) and
`get_organizer_statistics(organizer_id)` (procedure) centralize
commonly needed calculations so any client connecting to the database
gets consistent results without duplicating the logic.

### Q18. How is authentication implemented, and why not store plaintext passwords?
Passwords are hashed using Werkzeug's `generate_password_hash` (which
uses a salted scrypt/PBKDF2-style hash) before being stored; login
verifies with `check_password_hash`. Plaintext storage is avoided
because a database breach would otherwise expose every user's actual
password.

### Q19. How is role-based authorization enforced, and why is backend enforcement important?
A `@role_required(...)` decorator (see `routes/decorators.py`) checks
`current_user.role` on every admin/organizer/participant route and
returns `403 Forbidden` otherwise. This matters because hiding a link
in the UI does not stop someone from typing the URL directly — only a
server-side check can reliably block unauthorized access.

### Q20. How does your Flask app connect to MySQL?
Through SQLAlchemy configured with a `DATABASE_URL` of the form
`mysql+pymysql://user:password@host:port/dbname` (read from an
environment variable via `.env`), using the `PyMySQL` pure-Python MySQL
driver.

### Q21. What is database backup and recovery, and how would you back up this database?
Backup means creating a copy of the database that can restore it after
data loss; recovery is the process of restoring from that copy (or
from transaction logs) after a failure. This project's backup is a
logical dump via `mysqldump -u event_user -p event_management >
event_management_backup.sql`, restorable with `mysql ... <
event_management_backup.sql`. Crash recovery itself is handled
internally by MySQL's InnoDB storage engine via write-ahead/redo
logging, not by application code.
