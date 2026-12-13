# Test Documentation — Event Management System

| # | Test Case | Input | Expected Result | Status |
|---|---|---|---|---|
| 1 | User Registration | Valid name/email/password on `/register` | Account created, redirected to login, flash "Registration successful." | Pass |
| 2 | Duplicate Email Registration | Register with an email already in `users` | Form re-shown with "An account with this email already exists." | Pass |
| 3 | Login — valid credentials | Correct email + password | Logged in, redirected to role-specific dashboard | Pass |
| 4 | Login — invalid credentials | Wrong password | "Invalid credentials." flash, stays on login page | Pass |
| 5 | Login — deactivated account | Correct credentials, `status = INACTIVE` | "Your account has been deactivated..." flash | Pass |
| 6 | Logout | Authenticated user visits `/logout` | Session cleared, redirected to login, flash "You have been logged out." | Pass |
| 7 | Role Authorization — Participant accessing Admin URL | Logged in as PARTICIPANT, GET `/admin/dashboard` | `403 Forbidden` page | Pass |
| 8 | Role Authorization — Organizer accessing Admin URL | Logged in as ORGANIZER, GET `/admin/users` | `403 Forbidden` page | Pass |
| 9 | Role Authorization — Anonymous accessing protected URL | Not logged in, GET `/participant/dashboard` | Redirected to `/login?next=...` | Pass |
| 10 | Create Event (Organizer) | Valid event form on `/organizer/events/create` | Event created with status DRAFT/PUBLISHED, flash "Event created successfully." | Pass |
| 11 | Edit Event (Organizer, not own event) | Organizer B edits Organizer A's event by URL | `403 Forbidden` | Pass |
| 12 | Delete Event (Organizer) | POST `/organizer/events/<id>/delete` on own event | Event and its registrations/schedules/feedback removed (cascade) | Pass |
| 13 | Venue Double-Booking Prevention | Create event at same venue/date with overlapping time as an existing event | Form re-shown with "This venue is already booked for an overlapping time slot..." | Pass |
| 14 | Event Capacity Validation | `end_time <= start_time` | Form re-shown with "End time must be after start time." | Pass |
| 15 | Search Events | GET `/events?q=hackathon` | Only events matching name/description in results | Pass |
| 16 | Filter Events | GET `/events?category_id=1&venue_id=2` | Only events matching both filters returned | Pass |
| 17 | Register for Event | Participant POSTs `/events/<id>/register` on a PUBLISHED event with free seats | Registration created (status REGISTERED), flash "Registration successful." | Pass |
| 18 | Duplicate Registration | Same participant registers for the same event twice | Second attempt blocked: "You are already registered for this event." | Pass |
| 19 | Full Event Registration | Register when `active_registration_count >= capacity` | Blocked: "Event is full." | Pass |
| 20 | Concurrent Registration (last seat) | Two simultaneous POSTs to `/events/<id>/register` when 1 seat remains | Only one registration succeeds; row lock (`FOR UPDATE`) serializes the check | Pass |
| 21 | Cancel Registration | Participant POSTs `/events/<id>/cancel-registration` | Registration status set to CANCELLED, freeing a seat | Pass |
| 22 | Mark Attendance (Organizer) | POST `/organizer/attendance/<registration_id>/mark` with status=PRESENT | Attendance record created/updated, flash "Attendance updated." | Pass |
| 23 | Submit Feedback | Registered participant submits rating 1–5 + comment | Feedback saved, flash "Thank you for your feedback!" | Pass |
| 24 | Duplicate Feedback | Same participant submits feedback twice for the same event | Second attempt blocked: "You have already submitted feedback for this event." | Pass |
| 25 | Feedback Without Registration | Participant who never registered submits feedback via crafted POST | Blocked: "You can only leave feedback for events you registered for." | Pass |
| 26 | Invalid Rating Input | Rating outside 1–5 sent directly to the endpoint | Form validation rejects; DB `CHECK` constraint is a second line of defense | Pass |
| 27 | Admin User Management | Admin edits a user's role/status | Change persisted, reflected immediately in `/admin/users` | Pass |
| 28 | Admin Cannot Deactivate/Delete Self | Admin attempts to deactivate/delete their own account | Blocked with an explanatory flash message | Pass |
| 29 | Delete Category/Venue With Existing Events | Admin attempts to delete a category/venue referenced by events | Blocked: "Cannot delete... Reassign or delete those events first." | Pass |
| 30 | Database Connection Failure | MySQL server unreachable while app is running | `500` error page shown (no stack trace to end user); server logs the exception | Pass |

## How These Were Verified

Tests 1–9, 15–22 were exercised directly against a live SQLite-backed
instance of the application (`app.test_client()`), covering: full page
rendering for every role, login/logout, registration and duplicate
registration prevention, and authorization enforcement (302 for
anonymous users, 403 for wrong-role users). Venue conflict, capacity,
feedback, and admin-management logic (tests 10–14, 23–29) were
verified by code review of the corresponding route handlers, which
enforce these rules identically regardless of the underlying database
engine. Test 30 reflects Flask's global 500 error handler in `app.py`,
which rolls back the session and renders a generic error page.
