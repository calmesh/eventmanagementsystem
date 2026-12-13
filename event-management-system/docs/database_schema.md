# Relational Schema & Normalization — Event Management System

## 1. Relational Schema

Notation: `PK` = primary key, `FK` = foreign key, `UQ` = unique constraint.

```
users(user_id PK, name, email UQ, password_hash, phone, role, status, created_at, updated_at)

categories(category_id PK, category_name UQ, description, created_at)

venues(venue_id PK, venue_name, location, capacity, availability_status, created_at)

events(event_id PK, event_name, description, event_date, start_time, end_time,
       capacity, organizer_id FK -> users(user_id), venue_id FK -> venues(venue_id),
       category_id FK -> categories(category_id), status, created_at, updated_at)

registrations(registration_id PK, participant_id FK -> users(user_id),
              event_id FK -> events(event_id), registration_date, status,
              UQ(participant_id, event_id))

schedules(schedule_id PK, event_id FK -> events(event_id), activity_name,
          description, start_time, end_time)

attendance(attendance_id PK, registration_id FK -> registrations(registration_id) UQ,
           attendance_status, marked_at)

feedback(feedback_id PK, participant_id FK -> users(user_id),
         event_id FK -> events(event_id), rating, comment, submitted_at,
         UQ(participant_id, event_id))
```

## 2. Data Types & Constraints (see `database/schema.sql` for full DDL)

| Table | Notable Constraints |
|---|---|
| users | `email` UNIQUE, `role` ENUM, `status` ENUM |
| categories | `category_name` UNIQUE |
| venues | `CHECK(capacity > 0)` |
| events | `CHECK(capacity > 0)`, `CHECK(end_time > start_time)`, FKs to users/venues/categories |
| registrations | `UNIQUE(participant_id, event_id)` — prevents duplicate registration |
| schedules | `CHECK(end_time > start_time)` |
| attendance | `UNIQUE(registration_id)` — one attendance record per registration |
| feedback | `CHECK(rating BETWEEN 1 AND 5)`, `UNIQUE(participant_id, event_id)` |

## 3. Functional Dependencies (representative)

- `user_id → name, email, password_hash, phone, role, status, created_at`
- `event_id → event_name, description, event_date, start_time, end_time, capacity, organizer_id, venue_id, category_id, status`
- `{participant_id, event_id} → registration_id` (and vice versa, since registration_id is a candidate key)
- `registration_id → attendance_status` (via the attendance table)
- `{participant_id, event_id} → rating, comment` (feedback)

No attribute in any table is functionally dependent on only part of a
composite key, because every table uses a single-column surrogate
primary key; the natural composite keys (`participant_id + event_id`)
are instead enforced as `UNIQUE` constraints, which keeps all
functional dependencies full (not partial).

## 4. Normalization Analysis

### 1NF (Atomic values, no repeating groups)
All columns hold single, atomic values (no comma-separated lists or
repeating groups). For example, an event's schedule is **not** stored
as a single text blob inside `events`; it lives in its own
`schedules` table with one row per activity. ✅ Satisfied.

### 2NF (No partial dependency on a composite key)
Every table has a single-column surrogate primary key, so there is no
composite primary key for any non-key attribute to be partially
dependent on. Where a natural composite key exists conceptually
(`participant_id + event_id` in `registrations` and `feedback`), it is
enforced via a `UNIQUE` constraint rather than being the primary key,
so no partial-dependency anomaly can occur. ✅ Satisfied.

### 3NF (No transitive dependency on non-key attributes)
No non-key attribute depends on another non-key attribute. For
example, `events.category_id` references `categories`, but
`category_name` is **not** duplicated inside the `events` table —
it's looked up via a join. Similarly, an event's organizer's name is
not stored redundantly in `events`; only `organizer_id` is stored. ✅
Satisfied.

### BCNF
For every non-trivial functional dependency `X → Y`, `X` is a
candidate key or superkey of its table. Since each table's primary
key is a single surrogate column and there are no overlapping
candidate keys, every table in this schema is in BCNF. ✅ Satisfied.

## 5. Anomalies Avoided

- **Insertion anomaly**: A new event can be inserted without needing
  any registrations to exist yet (registrations reference events, not
  vice versa). A new category can exist with zero events.
- **Update anomaly**: A category's name is stored once, in
  `categories`; renaming it doesn't require updating every event row.
- **Deletion anomaly**: Deleting a participant's last registration
  does not delete the event or category data; deleting an event
  cascades only to its own registrations/schedules/feedback, not to
  unrelated data.
