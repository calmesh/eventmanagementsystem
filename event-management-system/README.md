# EventHub — Event Management System (Flask + MySQL)

A full-stack, database-driven Event Management System built as a college
DBMS project. Three roles — **Admin**, **Organizer**, and **Participant**
— share one MySQL database through a Flask backend rendered with
Jinja2 + Bootstrap 5.

---

## 1. Project Overview

EventHub lets organizers publish events, participants discover and
register for them, and admins oversee the whole platform. All numbers
you see in the UI (dashboard stats, seat counts, ratings) are computed
live from MySQL — nothing is hard-coded.

## 2. Features

- **Admin**: manage users (create/edit/delete/activate/deactivate),
  events, venues, categories; view all registrations, attendance, and
  feedback; live dashboard statistics.
- **Organizer**: create/edit/publish/cancel/delete events, manage event
  schedules, view registrations, mark attendance, view feedback.
- **Participant**: browse/search/filter events, register/cancel
  registration, view attendance history, submit feedback (1–5 stars).
- **Security**: hashed passwords (Werkzeug), CSRF protection on all
  forms, backend-enforced role-based authorization (not just hidden
  UI), parameterized ORM queries (no SQL injection), transactional and
  row-locked registration logic to prevent overbooking.
- **Database-driven**: every statistic, list, and table comes from
  MySQL via SQLAlchemy — no Python lists or JSON files as data stores.

## 3. Technology Stack

| Layer      | Technology |
|------------|------------|
| Backend    | Python 3, Flask, Flask-SQLAlchemy, Flask-Login, Flask-WTF |
| Database   | MySQL 8.0+ |
| Frontend   | HTML5, CSS3, JavaScript, Bootstrap 5, Jinja2, Font Awesome |
| Auth       | Werkzeug password hashing, Flask-Login sessions |

## 4. Requirements

- Python 3.10+
- MySQL Server 8.0+ (MySQL Workbench or CLI access)
- pip

## 5. Installation (Windows-first; Linux/macOS notes included)

### 5.1 Clone / copy the project

Copy the `event-management-system/` folder to your machine and open a
terminal inside it.

### 5.2 Create a virtual environment

**Windows (PowerShell or CMD):**
```powershell
python -m venv venv
venv\Scripts\activate
```

**Linux/macOS:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 5.3 Install dependencies

```bash
pip install -r requirements.txt
```

## 6. MySQL Setup

1. Open MySQL Workbench, MySQL CLI, or any MySQL client and connect to
   your local MySQL server.
2. Create a dedicated application user (recommended) or use an existing
   one with privileges to create databases:

```sql
CREATE USER 'event_user'@'localhost' IDENTIFIED BY 'your_password';
GRANT ALL PRIVILEGES ON event_management.* TO 'event_user'@'localhost';
FLUSH PRIVILEGES;
```

3. Run the schema script to create the database and all tables:

**Windows (CMD):**
```cmd
mysql -u event_user -p < database\schema.sql
```

**Linux/macOS:**
```bash
mysql -u event_user -p < database/schema.sql
```

4. (Optional but recommended) Load realistic sample data directly via SQL:

```bash
mysql -u event_user -p < database/sample_data.sql
```

5. (Optional) Load views, triggers, and stored procedures/functions for
   the DBMS demonstration:

```bash
mysql -u event_user -p < database/views.sql
mysql -u event_user -p < database/triggers.sql
mysql -u event_user -p < database/procedures.sql
```

> You can instead skip steps 3–4 and let `init_db.py` (Section 8)
> create the tables and demo data for you via SQLAlchemy — pick one
> approach, not both, to avoid conflicting table definitions.

## 7. Environment Configuration

Copy `.env.example` to `.env` and fill in real values:

**Windows:**
```cmd
copy .env.example .env
```

**Linux/macOS:**
```bash
cp .env.example .env
```

Edit `.env`:
```env
SECRET_KEY=replace-with-a-long-random-string
DATABASE_URL=mysql+pymysql://event_user:your_password@localhost:3306/event_management
FLASK_ENV=development
FLASK_DEBUG=1
```

Never commit your real `.env` file — it's already in `.gitignore`.

## 8. Database Initialization (tables + demo data via Python)

If you ran `schema.sql` and `sample_data.sql` manually (Section 6),
you can skip this. Otherwise, with your `.env` configured and MySQL
database `event_management` already created (`CREATE DATABASE
event_management;`), run:

```bash
python init_db.py --full
```

This creates all tables (matching `database/schema.sql`) and populates
a full demo dataset: 4 organizers/admin, 9 participants, 5 categories,
5 venues, 10 events, registrations, attendance, and feedback.

For just the three demo accounts (no sample events), run:
```bash
python init_db.py
```

To wipe and recreate everything from scratch:
```bash
python init_db.py --reset --full
```

## 9. Sample Login Credentials

All demo accounts share the password: **`Demo@1234`**

| Role        | Email                     |
|-------------|---------------------------|
| Admin       | admin@example.com         |
| Organizer   | organizer@example.com     |
| Organizer 2 | organizer2@example.com    |
| Organizer 3 | organizer3@example.com    |
| Participant | participant@example.com   |

(Additional participant accounts follow the pattern
`firstname.lastname@example.com`, e.g. `arjun.verma@example.com` — see
`database/sample_data.sql` for the full list. All use `Demo@1234`.)

## 10. How to Run

```bash
python app.py
```

Then open your browser to:

```
http://127.0.0.1:5000
```

## 11. Project Structure

```
event-management-system/
├── app.py                  # Application factory + public routes
├── config.py                # Configuration (reads .env)
├── init_db.py                # DB init / demo data seeding script
├── requirements.txt
├── .env.example
├── database/
│   ├── schema.sql            # DDL: tables, constraints, indexes
│   ├── sample_data.sql        # Realistic demo dataset
│   ├── queries.sql            # Demonstration SELECT/JOIN/subquery/etc.
│   ├── views.sql              # upcoming_events, summaries
│   ├── triggers.sql           # Capacity/rating safety-net triggers
│   └── procedures.sql         # Stored procedures + functions
├── models/                   # SQLAlchemy models (one per table)
├── routes/                   # Flask blueprints (auth/admin/organizer/participant/events)
├── templates/                # Jinja2 templates (public/admin/organizer/participant)
├── static/                   # CSS/JS
└── docs/                     # ER diagram, schema docs, DBMS concepts, testing, viva prep
```

## 12. DBMS Concepts Demonstrated

See `docs/dbms_concepts.md` for a full mapping of DDL, DML, DQL,
constraints, joins, subqueries, views, transactions, ACID,
concurrency control, triggers, and stored procedures/functions to
specific files and code in this project.

## 13. Troubleshooting

**`ModuleNotFoundError: No module named 'MySQLdb'` or similar**
→ Make sure `PyMySQL` is installed (`pip install -r requirements.txt`)
and that `DATABASE_URL` uses the `mysql+pymysql://` prefix.

**`sqlalchemy.exc.OperationalError: (2003, "Can't connect to MySQL server")`**
→ Confirm MySQL is running and the host/port/credentials in `.env`
are correct.

**`Access denied for user`**
→ Re-check the username/password and that you granted privileges on
`event_management.*` (Section 6, step 2).

**Changes to `.env` not taking effect**
→ Restart the Flask server after editing `.env`.

**Port 5000 already in use**
→ Run `python app.py` after setting a different port, e.g. edit the
`app.run(...)` call in `app.py` to use `port=5001`.

**Tables already exist / IntegrityError on init_db.py**
→ Use `python init_db.py --reset --full` to drop and recreate cleanly
(this deletes existing data — confirm only if that's what you want).
