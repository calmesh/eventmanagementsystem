from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

# Role constants
ROLE_ADMIN = "ADMIN"
ROLE_ORGANIZER = "ORGANIZER"
ROLE_PARTICIPANT = "PARTICIPANT"
ROLES = [ROLE_ADMIN, ROLE_ORGANIZER, ROLE_PARTICIPANT]

# Event status constants
EVENT_DRAFT = "DRAFT"
EVENT_PUBLISHED = "PUBLISHED"
EVENT_CANCELLED = "CANCELLED"
EVENT_COMPLETED = "COMPLETED"
EVENT_STATUSES = [EVENT_DRAFT, EVENT_PUBLISHED, EVENT_CANCELLED, EVENT_COMPLETED]

# Registration status constants
REG_REGISTERED = "REGISTERED"
REG_CANCELLED = "CANCELLED"
REGISTRATION_STATUSES = [REG_REGISTERED, REG_CANCELLED]

# Attendance status constants
ATT_PRESENT = "PRESENT"
ATT_ABSENT = "ABSENT"
ATTENDANCE_STATUSES = [ATT_PRESENT, ATT_ABSENT]

# Import models so they register with SQLAlchemy metadata when this
# package is imported (needed for db.create_all() / migrations to see them).
from models.user import User            # noqa: E402,F401
from models.category import Category    # noqa: E402,F401
from models.venue import Venue          # noqa: E402,F401
from models.event import Event          # noqa: E402,F401
from models.registration import Registration  # noqa: E402,F401
from models.schedule import Schedule    # noqa: E402,F401
from models.attendance import Attendance  # noqa: E402,F401
from models.feedback import Feedback    # noqa: E402,F401
