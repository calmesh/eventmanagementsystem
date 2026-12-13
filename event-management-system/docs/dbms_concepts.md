# DBMS Concepts Demonstrated — Event Management System

This document maps each core DBMS concept to where it is implemented
in this project, for review or viva purposes.

## DDL (Data Definition Language)
`database/schema.sql` — `CREATE DATABASE`, `CREATE TABLE`,
`CREATE INDEX`, `ALTER`-style constraints inline (`PRIMARY KEY`,
`FOREIGN KEY`, `UNIQUE`, `CHECK`, `DEFAULT`). Also mirrored as
SQLAlchemy model definitions in `models/*.py`, which generate
equivalent DDL via `db.create_all()`.

## DML (Data Manipulation Language)
`INSERT` in `database/sample_data.sql` and throughout `routes/*.py`
(e.g. `db.session.add(...)`); `UPDATE` (e.g. editing an event in
`routes/organizer.py::edit_event`); `DELETE` (e.g.
`routes/admin.py::delete_user`).

## DQL (Data Query Language)
`SELECT` queries throughout `routes/*.py` via SQLAlchemy's query API,
and raw demonstration queries in `database/queries.sql`.

## Constraints
- `PRIMARY KEY` — every table (`*_id` columns).
- `FOREIGN KEY` — `events.organizer_id/venue_id/category_id`,
  `registrations.participant_id/event_id`, etc.
- `UNIQUE` — `users.email`, `categories.category_name`,
  `registrations(participant_id, event_id)`,
  `feedback(participant_id, event_id)`, `attendance.registration_id`.
- `CHECK` — `venues.capacity > 0`, `events.capacity > 0`,
  `events.end_time > start_time`, `feedback.rating BETWEEN 1 AND 5`.
- `NOT NULL` / `DEFAULT` — throughout `schema.sql`.

## Joins
`database/queries.sql` Section 5 demonstrates `INNER JOIN`,
`LEFT JOIN`, `RIGHT JOIN`, a `FULL OUTER JOIN` equivalent via `UNION`,
`CROSS JOIN`, and a `SELF JOIN`.

## Subqueries
`database/queries.sql` Section 6: a scalar subquery (events with
above-average capacity), a subquery in `WHERE ... NOT IN` (participants
with no feedback), and a correlated subquery (per-event registration
count).

## Views
`database/views.sql`: `upcoming_events`, `event_registration_summary`,
`event_feedback_summary`.

## Transactions & ACID
`routes/events.py::register_for_event` wraps the capacity check and
registration insert in a single database transaction, using
`SELECT ... FOR UPDATE` to lock the event row. If any step fails, the
transaction is rolled back (`db.session.rollback()`), and only a
successful path is committed (`db.session.commit()`) — demonstrating
**Atomicity** (all-or-nothing), **Consistency** (capacity and
uniqueness constraints are never violated), **Isolation** (the row
lock prevents another concurrent registration from reading a stale
seat count), and **Durability** (once committed, MySQL persists the
change).

## Concurrency Control
The same `register_for_event` function uses pessimistic row locking
(`with_for_update()`, which MySQL's InnoDB engine translates to
`SELECT ... FOR UPDATE`) so that two participants registering for the
last seat at the same moment cannot both succeed — one transaction
blocks until the other commits or rolls back, then re-checks capacity.

## Triggers
`database/triggers.sql`: `BEFORE INSERT`/`BEFORE UPDATE` triggers on
`registrations` as a database-level safety net against overbooking
(in addition to the application-level transaction above), a
`BEFORE UPDATE` trigger on `events` to auto-transition past-dated
published events to `COMPLETED`, and a `BEFORE INSERT` trigger on
`feedback` reinforcing the rating range.

## Stored Procedures & Functions
`database/procedures.sql`: functions `get_available_seats(event_id)`
and `get_average_event_rating(event_id)`; procedures
`get_event_registration_count(event_id)`,
`get_participant_events(participant_id)`, and
`get_organizer_statistics(organizer_id)`.

## Authentication & Authorization
Passwords are hashed with Werkzeug (`generate_password_hash` /
`check_password_hash`) in `models/user.py`. Sessions are managed by
Flask-Login. Role-based authorization is enforced on the backend via
the `@role_required(...)` decorator in `routes/decorators.py`, applied
to every admin/organizer/participant route — so even direct URL access
by the wrong role returns `403 Forbidden`.

## Database Connectivity
Flask connects to MySQL through SQLAlchemy's `PyMySQL` driver,
configured via the `DATABASE_URL` environment variable in `config.py`
(e.g. `mysql+pymysql://user:pass@host:3306/event_management`).

## Backup & Recovery (concept)
A logical backup can be created any time with:
```bash
mysqldump -u event_user -p event_management > event_management_backup.sql
```
and restored with:
```bash
mysql -u event_user -p event_management < event_management_backup.sql
```
This project does not implement MySQL's internal crash-recovery
mechanisms in application code — that is handled by MySQL's InnoDB
storage engine itself (write-ahead logging / redo logs), which is
what makes the Durability guarantee above possible.
