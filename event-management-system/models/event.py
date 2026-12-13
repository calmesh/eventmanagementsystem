from datetime import datetime
from models import db, EVENT_STATUSES, EVENT_DRAFT


class Event(db.Model):
    __tablename__ = "events"

    event_id = db.Column(db.Integer, primary_key=True)
    event_name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    event_date = db.Column(db.Date, nullable=False, index=True)
    start_time = db.Column(db.Time, nullable=False)
    end_time = db.Column(db.Time, nullable=False)
    capacity = db.Column(db.Integer, nullable=False)
    organizer_id = db.Column(db.Integer, db.ForeignKey("users.user_id", ondelete="CASCADE"), nullable=False, index=True)
    venue_id = db.Column(db.Integer, db.ForeignKey("venues.venue_id", ondelete="RESTRICT"), nullable=False, index=True)
    category_id = db.Column(db.Integer, db.ForeignKey("categories.category_id", ondelete="RESTRICT"), nullable=False, index=True)
    status = db.Column(db.Enum(*EVENT_STATUSES, name="event_status"), nullable=False, default=EVENT_DRAFT)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    registrations = db.relationship("Registration", backref="event", lazy="dynamic", cascade="all, delete-orphan")
    schedules = db.relationship("Schedule", backref="event", lazy="dynamic", cascade="all, delete-orphan")
    feedbacks = db.relationship("Feedback", backref="event", lazy="dynamic", cascade="all, delete-orphan")

    __table_args__ = (
        db.CheckConstraint("capacity > 0", name="ck_event_capacity_positive"),
        db.CheckConstraint("end_time > start_time", name="ck_event_end_after_start"),
    )

    @property
    def active_registration_count(self):
        from models import REG_REGISTERED
        return self.registrations.filter_by(status=REG_REGISTERED).count()

    @property
    def available_seats(self):
        return max(self.capacity - self.active_registration_count, 0)

    @property
    def average_rating(self):
        ratings = [f.rating for f in self.feedbacks]
        if not ratings:
            return None
        return round(sum(ratings) / len(ratings), 2)

    def __repr__(self):
        return f"<Event {self.event_name} on {self.event_date}>"
