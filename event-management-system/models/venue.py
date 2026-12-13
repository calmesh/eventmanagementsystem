from datetime import datetime
from models import db


class Venue(db.Model):
    __tablename__ = "venues"

    venue_id = db.Column(db.Integer, primary_key=True)
    venue_name = db.Column(db.String(150), nullable=False)
    location = db.Column(db.String(255), nullable=False)
    capacity = db.Column(db.Integer, nullable=False)
    availability_status = db.Column(db.String(20), nullable=False, default="AVAILABLE")  # AVAILABLE / UNAVAILABLE
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    events = db.relationship("Event", backref="venue", lazy="dynamic")

    __table_args__ = (
        db.CheckConstraint("capacity > 0", name="ck_venue_capacity_positive"),
    )

    def __repr__(self):
        return f"<Venue {self.venue_name}>"
