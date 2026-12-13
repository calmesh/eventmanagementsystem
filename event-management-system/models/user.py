from datetime import datetime

from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

from models import db, ROLES


class User(db.Model, UserMixin):
    __tablename__ = "users"

    user_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    phone = db.Column(db.String(20), nullable=True)
    role = db.Column(db.Enum(*ROLES, name="user_role"), nullable=False)
    status = db.Column(db.String(20), nullable=False, default="ACTIVE")  # ACTIVE / INACTIVE
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    organized_events = db.relationship(
        "Event", backref="organizer", foreign_keys="Event.organizer_id", lazy="dynamic"
    )
    registrations = db.relationship(
        "Registration", backref="participant", foreign_keys="Registration.participant_id", lazy="dynamic"
    )
    feedbacks = db.relationship(
        "Feedback", backref="participant", foreign_keys="Feedback.participant_id", lazy="dynamic"
    )

    def set_password(self, raw_password):
        self.password_hash = generate_password_hash(raw_password)

    def check_password(self, raw_password):
        return check_password_hash(self.password_hash, raw_password)

    def get_id(self):
        # Required by Flask-Login
        return str(self.user_id)

    @property
    def is_active_user(self):
        return self.status == "ACTIVE"

    def __repr__(self):
        return f"<User {self.email} ({self.role})>"
