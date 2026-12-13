from datetime import datetime
from models import db, ATTENDANCE_STATUSES


class Attendance(db.Model):
    __tablename__ = "attendance"

    attendance_id = db.Column(db.Integer, primary_key=True)
    registration_id = db.Column(
        db.Integer,
        db.ForeignKey("registrations.registration_id", ondelete="CASCADE"),
        nullable=False,
        unique=True,  # one attendance record per registration
        index=True,
    )
    attendance_status = db.Column(db.Enum(*ATTENDANCE_STATUSES, name="attendance_status_enum"), nullable=False)
    marked_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f"<Attendance registration={self.registration_id} status={self.attendance_status}>"
