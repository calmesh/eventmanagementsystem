from datetime import datetime
from models import db, REG_REGISTERED, REGISTRATION_STATUSES


class Registration(db.Model):
    __tablename__ = "registrations"

    registration_id = db.Column(db.Integer, primary_key=True)
    participant_id = db.Column(db.Integer, db.ForeignKey("users.user_id", ondelete="CASCADE"), nullable=False, index=True)
    event_id = db.Column(db.Integer, db.ForeignKey("events.event_id", ondelete="CASCADE"), nullable=False, index=True)
    registration_date = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.Enum(*REGISTRATION_STATUSES, name="registration_status"), nullable=False, default=REG_REGISTERED)

    attendance = db.relationship("Attendance", backref="registration", uselist=False, cascade="all, delete-orphan")

    __table_args__ = (
        db.UniqueConstraint("participant_id", "event_id", name="uq_participant_event"),
    )

    def __repr__(self):
        return f"<Registration participant={self.participant_id} event={self.event_id} status={self.status}>"
