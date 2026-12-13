from datetime import date

from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user

from models import db, Event, Registration, Attendance, Feedback, ROLE_PARTICIPANT, REG_REGISTERED, ATT_PRESENT

participant_bp = Blueprint("participant", __name__, url_prefix="/participant")


from routes.decorators import role_required  # noqa: E402


@participant_bp.route("/dashboard")
@login_required
@role_required(ROLE_PARTICIPANT)
def dashboard():
    my_regs = Registration.query.filter_by(participant_id=current_user.user_id, status=REG_REGISTERED)

    upcoming = (
        my_regs.join(Event, Registration.event_id == Event.event_id)
        .filter(Event.event_date >= date.today())
        .count()
    )
    pending = upcoming  # events registered for but not yet attended
    total_registrations = my_regs.count()

    attended = (
        db.session.query(Attendance)
        .join(Registration, Attendance.registration_id == Registration.registration_id)
        .filter(Registration.participant_id == current_user.user_id, Attendance.attendance_status == ATT_PRESENT)
        .count()
    )

    feedback_count = Feedback.query.filter_by(participant_id=current_user.user_id).count()

    stats = {
        "total_registrations": total_registrations,
        "upcoming": upcoming,
        "attended": attended,
        "pending": pending,
        "feedback_count": feedback_count,
    }

    upcoming_events = (
        db.session.query(Event)
        .join(Registration, Registration.event_id == Event.event_id)
        .filter(
            Registration.participant_id == current_user.user_id,
            Registration.status == REG_REGISTERED,
            Event.event_date >= date.today(),
        )
        .order_by(Event.event_date.asc())
        .limit(5)
        .all()
    )

    return render_template("participant/dashboard.html", stats=stats, upcoming_events=upcoming_events)


@participant_bp.route("/registrations")
@login_required
@role_required(ROLE_PARTICIPANT)
def registrations():
    regs = (
        Registration.query.filter_by(participant_id=current_user.user_id)
        .order_by(Registration.registration_date.desc())
        .all()
    )
    return render_template("participant/registrations.html", registrations=regs)


@participant_bp.route("/attendance")
@login_required
@role_required(ROLE_PARTICIPANT)
def attendance():
    records = (
        db.session.query(Attendance, Registration, Event)
        .join(Registration, Attendance.registration_id == Registration.registration_id)
        .join(Event, Registration.event_id == Event.event_id)
        .filter(Registration.participant_id == current_user.user_id)
        .order_by(Event.event_date.desc())
        .all()
    )
    return render_template("participant/attendance.html", records=records)


@participant_bp.route("/feedback")
@login_required
@role_required(ROLE_PARTICIPANT)
def feedback():
    items = (
        Feedback.query.filter_by(participant_id=current_user.user_id)
        .order_by(Feedback.submitted_at.desc())
        .all()
    )
    return render_template("participant/feedback.html", items=items)


@participant_bp.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        phone = request.form.get("phone", "").strip()
        if not name:
            flash("Name is required.", "danger")
        else:
            current_user.name = name
            current_user.phone = phone or None
            db.session.commit()
            flash("Profile updated successfully.", "success")
        return redirect(url_for("participant.profile"))

    return render_template("participant/profile.html")
