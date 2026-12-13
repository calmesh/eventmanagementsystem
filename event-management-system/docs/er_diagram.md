# ER Model — Event Management System

## Entities and Key Attributes

| Entity | Key Attributes |
|---|---|
| **User** | user_id (PK), name, email (unique), password_hash, phone, role, status |
| **Category** | category_id (PK), category_name (unique), description |
| **Venue** | venue_id (PK), venue_name, location, capacity, availability_status |
| **Event** | event_id (PK), event_name, description, event_date, start_time, end_time, capacity, status |
| **Registration** | registration_id (PK), registration_date, status |
| **Schedule** | schedule_id (PK), activity_name, description, start_time, end_time |
| **Attendance** | attendance_id (PK), attendance_status, marked_at |
| **Feedback** | feedback_id (PK), rating, comment, submitted_at |

## Relationships, Cardinality, and Participation

1. **User (Organizer) — Event**
   One organizer *organizes* many events; each event has exactly one
   organizer.
   Cardinality: **1 : N**. Participation: Event's participation is
   *total* (an event cannot exist without an organizer); User's
   participation in this relationship is *partial* (not every user is
   an organizer with events).

2. **Category — Event**
   One category *classifies* many events; each event belongs to
   exactly one category.
   Cardinality: **1 : N**. Participation: total on Event, partial on
   Category.

3. **Venue — Event**
   One venue *hosts* many events (at different times); each event is
   held at exactly one venue.
   Cardinality: **1 : N**. Participation: total on Event, partial on
   Venue.

4. **User (Participant) — Event (via Registration)**
   A participant can register for many events, and an event can have
   many participants. This is a **many-to-many** relationship,
   resolved via the associative entity **Registration**, which also
   carries its own attributes (registration_date, status).
   Cardinality: **M : N** (User ↔ Event), realized as **1 : N** from
   User to Registration and **1 : N** from Event to Registration.
   A `UNIQUE(participant_id, event_id)` constraint prevents a
   participant from registering twice for the same event.

5. **Event — Schedule**
   One event has many schedule/agenda items; each schedule item
   belongs to exactly one event.
   Cardinality: **1 : N**. Participation: total on Schedule, partial
   on Event (an event may have zero schedule items).

6. **Registration — Attendance**
   Each registration has at most one attendance record (marked
   Present/Absent); an attendance record belongs to exactly one
   registration.
   Cardinality: **1 : 1** (enforced via a `UNIQUE` constraint on
   `attendance.registration_id`). Participation: partial on
   Registration (attendance may not yet be marked), total on
   Attendance.

7. **User (Participant) — Event (via Feedback)**
   A participant can leave feedback for many events; an event can
   receive feedback from many participants — again a many-to-many
   relationship, resolved via the **Feedback** entity, restricted by
   `UNIQUE(participant_id, event_id)` to one feedback entry per
   participant per event.
   Cardinality: **M : N**, realized as two **1 : N** relationships
   through Feedback.

## Simplified ER Diagram (textual)

```
        organizes            classified_by          hosted_at
 User ───────────────► Event ◄───────────────  Category   Venue
 (Organizer)     1        N        N        1

                    │ 1
                    │
                    │ N
              Schedule

 User ──< Registration >── Event         User ──< Feedback >── Event
(Participant)   M   1  N  1  M       (Participant)  M   1  N  1  M

 Registration ── 1:1 ── Attendance
```

## Notes

- All relationships are enforced at the database level via `FOREIGN
  KEY` constraints with appropriate `ON DELETE`/`ON UPDATE` behavior
  (see `database/schema.sql`).
- Weak entities: none — every entity has its own single-column
  surrogate primary key (`*_id`), which simplifies foreign-key
  references from the associative entities (Registration, Feedback,
  Attendance, Schedule).
