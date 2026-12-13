"""
Initialize the Event Management System database.

This script:
1. Creates all tables via SQLAlchemy (based on the models/ package).
2. Seeds a demo Admin, Organizer, and Participant account if the
   database is empty.
3. Optionally loads full realistic sample data (events, registrations,
   attendance, feedback) so the app is immediately demo-able.

Usage (from the project root, with your virtual environment active and
.env configured):

    python init_db.py            # create tables + minimal demo accounts
    python init_db.py --full     # create tables + full sample dataset
    python init_db.py --reset    # drop all tables first, then recreate
"""

import argparse
import sys
from datetime import date, time, timedelta

from app import create_app
from models import db, User, Category, Venue, Event, Registration, Schedule, Attendance, Feedback
from models import ROLE_ADMIN, ROLE_ORGANIZER, ROLE_PARTICIPANT, EVENT_PUBLISHED, EVENT_COMPLETED
from models import REG_REGISTERED, ATT_PRESENT, ATT_ABSENT

DEMO_PASSWORD = "Demo@1234"


def create_minimal_demo_accounts():
    if User.query.count() > 0:
        print("Users already exist - skipping demo account creation.")
        return

    admin = User(name="Ava Sharma", email="admin@example.com", role=ROLE_ADMIN, status="ACTIVE")
    admin.set_password(DEMO_PASSWORD)

    organizer = User(name="Rohan Mehta", email="organizer@example.com", role=ROLE_ORGANIZER, status="ACTIVE")
    organizer.set_password(DEMO_PASSWORD)

    participant = User(name="Diya Kapoor", email="participant@example.com", role=ROLE_PARTICIPANT, status="ACTIVE")
    participant.set_password(DEMO_PASSWORD)

    db.session.add_all([admin, organizer, participant])
    db.session.commit()
    print("Created demo Admin, Organizer, and Participant accounts.")
    print(f"  Password for all demo accounts: {DEMO_PASSWORD}")


def create_full_sample_data():
    if Event.query.count() > 0:
        print("Sample events already exist - skipping full sample data load.")
        return

    create_minimal_demo_accounts()

    admin = User.query.filter_by(email="admin@example.com").first()
    organizer = User.query.filter_by(email="organizer@example.com").first()

    # Additional organizers and participants
    organizer2 = User(name="Priya Nair", email="organizer2@example.com", role=ROLE_ORGANIZER, status="ACTIVE")
    organizer2.set_password(DEMO_PASSWORD)
    organizer3 = User(name="Karthik Iyer", email="organizer3@example.com", role=ROLE_ORGANIZER, status="ACTIVE")
    organizer3.set_password(DEMO_PASSWORD)
    db.session.add_all([organizer2, organizer3])

    participants = []
    names = [
        "Arjun Verma", "Sneha Reddy", "Vikram Singh", "Meera Pillai", "Aditya Rao",
        "Kavya Menon", "Rahul Gupta", "Ishita Bose", "Farhan Ali",
    ]
    for i, name in enumerate(names, start=1):
        email = name.lower().replace(" ", ".") + "@example.com"
        p = User(name=name, email=email, role=ROLE_PARTICIPANT, status="ACTIVE")
        p.set_password(DEMO_PASSWORD)
        participants.append(p)
    db.session.add_all(participants)
    db.session.commit()

    all_participants = User.query.filter_by(role=ROLE_PARTICIPANT).all()

    # Categories
    categories = {
        name: Category(category_name=name, description=desc)
        for name, desc in [
            ("Technical", "Hackathons, coding contests, and tech talks"),
            ("Cultural", "Music, dance, drama, and art events"),
            ("Sports", "Indoor and outdoor sporting events"),
            ("Workshop", "Hands-on skill-building sessions"),
            ("Seminar", "Guest lectures and knowledge-sharing sessions"),
        ]
    }
    db.session.add_all(categories.values())

    # Venues
    venues = {
        name: Venue(venue_name=name, location=loc, capacity=cap)
        for name, loc, cap in [
            ("Main Auditorium", "Block A, Ground Floor", 300),
            ("Seminar Hall 1", "Block B, First Floor", 120),
            ("Open Air Theatre", "Central Lawn", 500),
            ("Computer Lab 3", "Block C, Second Floor", 60),
            ("Sports Complex", "Near East Gate", 200),
        ]
    }
    db.session.add_all(venues.values())
    db.session.commit()

    today = date.today()

    def d(offset_days):
        return today + timedelta(days=offset_days)

    events_data = [
        dict(name="CodeSprint Hackathon", desc="24-hour hackathon for building real-world web apps.",
             date_=d(30), start=time(9, 0), end=time(18, 0), cap=100,
             organizer=organizer, venue=venues["Computer Lab 3"], category=categories["Technical"], status=EVENT_PUBLISHED),
        dict(name="Annual Cultural Fest", desc="A celebration of music, dance, and drama performances.",
             date_=d(45), start=time(17, 0), end=time(21, 0), cap=400,
             organizer=organizer2, venue=venues["Open Air Theatre"], category=categories["Cultural"], status=EVENT_PUBLISHED),
        dict(name="Inter-College Basketball Cup", desc="Knockout basketball tournament between college teams.",
             date_=d(40), start=time(8, 0), end=time(17, 0), cap=150,
             organizer=organizer3, venue=venues["Sports Complex"], category=categories["Sports"], status=EVENT_PUBLISHED),
        dict(name="AI & Machine Learning Workshop", desc="Hands-on workshop covering ML fundamentals with Python.",
             date_=d(15), start=time(10, 0), end=time(16, 0), cap=60,
             organizer=organizer, venue=venues["Computer Lab 3"], category=categories["Workshop"], status=EVENT_PUBLISHED),
        dict(name="Guest Lecture: Future of Databases", desc="Industry expert talk on modern database systems.",
             date_=d(10), start=time(14, 0), end=time(16, 0), cap=120,
             organizer=organizer2, venue=venues["Seminar Hall 1"], category=categories["Seminar"], status=EVENT_PUBLISHED),
        dict(name="Web Development Bootcamp", desc="Two-day intensive bootcamp on full-stack web development.",
             date_=d(60), start=time(9, 30), end=time(17, 30), cap=80,
             organizer=organizer, venue=venues["Computer Lab 3"], category=categories["Workshop"], status="DRAFT"),
        dict(name="Spring Music Night", desc="An evening of live music performances by student bands.",
             date_=d(-25), start=time(18, 0), end=time(21, 0), cap=300,
             organizer=organizer2, venue=venues["Open Air Theatre"], category=categories["Cultural"], status=EVENT_COMPLETED),
        dict(name="Database Design Seminar", desc="Seminar on normalization, indexing, and query optimization.",
             date_=d(-30), start=time(11, 0), end=time(13, 0), cap=100,
             organizer=organizer3, venue=venues["Seminar Hall 1"], category=categories["Seminar"], status=EVENT_COMPLETED),
        dict(name="Cricket Championship", desc="Annual inter-department cricket championship.",
             date_=d(55), start=time(8, 0), end=time(18, 0), cap=200,
             organizer=organizer3, venue=venues["Sports Complex"], category=categories["Sports"], status=EVENT_PUBLISHED),
        dict(name="Robotics Expo", desc="Showcase of student robotics projects and live demos.",
             date_=d(65), start=time(10, 0), end=time(15, 0), cap=100,
             organizer=organizer, venue=venues["Main Auditorium"], category=categories["Technical"], status=EVENT_PUBLISHED),
    ]

    events = []
    for ev in events_data:
        event = Event(
            event_name=ev["name"], description=ev["desc"], event_date=ev["date_"],
            start_time=ev["start"], end_time=ev["end"], capacity=ev["cap"],
            organizer_id=ev["organizer"].user_id, venue_id=ev["venue"].venue_id,
            category_id=ev["category"].category_id, status=ev["status"],
        )
        events.append(event)
    db.session.add_all(events)
    db.session.commit()

    # Schedules for the hackathon and cultural fest
    hackathon = events[0]
    fest = events[1]
    db.session.add_all([
        Schedule(event_id=hackathon.event_id, activity_name="Opening Ceremony",
                 description="Welcome address and rules briefing", start_time=time(9, 0), end_time=time(9, 30)),
        Schedule(event_id=hackathon.event_id, activity_name="Hacking Begins",
                 description="Teams start building their projects", start_time=time(9, 30), end_time=time(17, 0)),
        Schedule(event_id=hackathon.event_id, activity_name="Judging & Demos",
                 description="Teams present their projects to judges", start_time=time(17, 0), end_time=time(18, 0)),
        Schedule(event_id=fest.event_id, activity_name="Dance Performances",
                 description="Group and solo dance acts", start_time=time(17, 0), end_time=time(18, 30)),
        Schedule(event_id=fest.event_id, activity_name="Music Performances",
                 description="Live band performances", start_time=time(18, 30), end_time=time(21, 0)),
    ])

    # Registrations - spread participants across events
    registrations = []
    for idx, event in enumerate(events):
        subset = all_participants[idx % len(all_participants): idx % len(all_participants) + 4]
        if len(subset) < 2:
            subset = all_participants[:4]
        for participant in subset:
            registrations.append(Registration(participant_id=participant.user_id, event_id=event.event_id, status=REG_REGISTERED))
    db.session.add_all(registrations)
    db.session.commit()

    # Attendance + feedback for the two completed events
    completed_events = [e for e in events if e.status == EVENT_COMPLETED]
    for event in completed_events:
        regs = Registration.query.filter_by(event_id=event.event_id, status=REG_REGISTERED).all()
        for i, reg in enumerate(regs):
            status = ATT_PRESENT if i % 3 != 0 else ATT_ABSENT
            db.session.add(Attendance(registration_id=reg.registration_id, attendance_status=status))
            if status == ATT_PRESENT:
                db.session.add(Feedback(
                    participant_id=reg.participant_id,
                    event_id=event.event_id,
                    rating=4 + (i % 2),
                    comment="Great event, well organized!" if i % 2 == 0 else "Enjoyed it, could improve timing.",
                ))
    db.session.commit()

    print("Full sample dataset created: categories, venues, events, schedules, registrations, attendance, feedback.")


def main():
    parser = argparse.ArgumentParser(description="Initialize the Event Management System database.")
    parser.add_argument("--full", action="store_true", help="Load full realistic sample data (events, registrations, etc.)")
    parser.add_argument("--reset", action="store_true", help="Drop all tables before recreating them (DESTROYS existing data)")
    args = parser.parse_args()

    app = create_app()
    with app.app_context():
        if args.reset:
            confirm = input("This will DROP ALL TABLES and destroy existing data. Type 'yes' to continue: ")
            if confirm.strip().lower() != "yes":
                print("Aborted.")
                sys.exit(0)
            db.drop_all()
            print("Dropped all tables.")

        db.create_all()
        print("Ensured all tables exist.")

        if args.full:
            create_full_sample_data()
        else:
            create_minimal_demo_accounts()

    print("\nDatabase initialization complete.")
    print("Demo login credentials (password for all: Demo@1234):")
    print("  Admin:        admin@example.com")
    print("  Organizer:    organizer@example.com")
    print("  Participant:  participant@example.com")


if __name__ == "__main__":
    main()
