from datetime import date

from flask import Blueprint, render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user

from models import (
    db, Event, Category, Venue, Registration, Attendance, Feedback,
    ROLE_ORGANIZER, EVENT_PUBLISHED, EVENT_DRAFT, EVENT_CANCELLED, REG_REGISTERED,
    ATT_PRESENT, ATT_ABSENT,
)
from routes.decorators import role_required
from routes.forms import EventForm, ScheduleForm

organizer_bp = Blueprint("organizer", __name__, url_prefix="/organizer")


def _own_event_or_404(event_id):
    event = Event.query.get_or_404(event_id)
    if event.organizer_id != current_user.user_id:
        abort(403)
    return event


def _venue_conflict(venue_id, event_date, start_time, end_time, exclude_event_id=None):
    """Return True if another (non-cancelled) event already occupies this
    venue on this date with an overlapping time range."""
    query = Event.query.filter(
        Event.venue_id == venue_id,
        Event.event_date == event_date,
        Event.status != EVENT_CANCELLED,
        Event.start_time < end_time,
        Event.end_time > start_time,
    )
    if exclude_event_id:
        query = query.filter(Event.event_id != exclude_event_id)
    return query.first() is not None


@organizer_bp.route("/dashboard")
@login_required
@role_required(ROLE_ORGANIZER)
def dashboard():
    my_events = Event.query.filter_by(organizer_id=current_user.user_id)
    upcoming = my_events.filter(Event.event_date >= date.today(), Event.status == EVENT_PUBLISHED).count()

    total_registrations = (
        db.session.query(Registration)
        .join(Event, Registration.event_id == Event.event_id)
        .filter(Event.organizer_id == current_user.user_id, Registration.status == REG_REGISTERED)
        .count()
    )

    total_participants = (
        db.session.query(Registration.participant_id)
        .join(Event, Registration.event_id == Event.event_id)
        .filter(Event.organizer_id == current_user.user_id, Registration.status == REG_REGISTERED)
        .distinct()
        .count()
    )

    ratings = (
        db.session.query(Feedback.rating)
        .join(Event, Feedback.event_id == Event.event_id)
        .filter(Event.organizer_id == current_user.user_id)
        .all()
    )
    ratings = [r[0] for r in ratings]
    avg_rating = round(sum(ratings) / len(ratings), 2) if ratings else None

    total_present = (
        db.session.query(Attendance)
        .join(Registration, Attendance.registration_id == Registration.registration_id)
        .join(Event, Registration.event_id == Event.event_id)
        .filter(Event.organizer_id == current_user.user_id, Attendance.attendance_status == ATT_PRESENT)
        .count()
    )
    total_absent = (
        db.session.query(Attendance)
        .join(Registration, Attendance.registration_id == Registration.registration_id)
        .join(Event, Registration.event_id == Event.event_id)
        .filter(Event.organizer_id == current_user.user_id, Attendance.attendance_status == ATT_ABSENT)
        .count()
    )

    stats = {
        "my_events": my_events.count(),
        "upcoming_events": upcoming,
        "total_registrations": total_registrations,
        "total_participants": total_participants,
        "avg_rating": avg_rating,
        "total_present": total_present,
        "total_absent": total_absent,
    }

    recent_events = my_events.order_by(Event.event_date.desc()).limit(5).all()

    return render_template("organizer/dashboard.html", stats=stats, recent_events=recent_events)


@organizer_bp.route("/events")
@login_required
@role_required(ROLE_ORGANIZER)
def my_events():
    events = Event.query.filter_by(organizer_id=current_user.user_id).order_by(Event.event_date.desc()).all()
    return render_template("organizer/events.html", events=events)


@organizer_bp.route("/events/create", methods=["GET", "POST"])
@login_required
@role_required(ROLE_ORGANIZER)
def create_event():
    form = EventForm()
    form.category_id.choices = [(c.category_id, c.category_name) for c in Category.query.order_by(Category.category_name)]
    form.venue_id.choices = [(v.venue_id, v.venue_name) for v in Venue.query.filter_by(availability_status="AVAILABLE").order_by(Venue.venue_name)]

    if form.validate_on_submit():
        if form.end_time.data <= form.start_time.data:
            flash("End time must be after start time.", "danger")
            return render_template("organizer/create_event.html", form=form)

        if _venue_conflict(form.venue_id.data, form.event_date.data, form.start_time.data, form.end_time.data):
            flash("This venue is already booked for an overlapping time slot on that date.", "danger")
            return render_template("organizer/create_event.html", form=form)

        event = Event(
            event_name=form.event_name.data.strip(),
            description=form.description.data.strip() if form.description.data else None,
            event_date=form.event_date.data,
            start_time=form.start_time.data,
            end_time=form.end_time.data,
            capacity=form.capacity.data,
            category_id=form.category_id.data,
            venue_id=form.venue_id.data,
            organizer_id=current_user.user_id,
            status=form.status.data or EVENT_DRAFT,
        )
        db.session.add(event)
        db.session.commit()
        flash("Event created successfully.", "success")
        return redirect(url_for("organizer.my_events"))

    return render_template("organizer/create_event.html", form=form)


@organizer_bp.route("/events/<int:event_id>/edit", methods=["GET", "POST"])
@login_required
@role_required(ROLE_ORGANIZER)
def edit_event(event_id):
    event = _own_event_or_404(event_id)
    form = EventForm(obj=event)
    form.category_id.choices = [(c.category_id, c.category_name) for c in Category.query.order_by(Category.category_name)]
    form.venue_id.choices = [(v.venue_id, v.venue_name) for v in Venue.query.order_by(Venue.venue_name)]

    if request.method == "GET":
        form.category_id.data = event.category_id
        form.venue_id.data = event.venue_id
        form.status.data = event.status

    if form.validate_on_submit():
        if form.end_time.data <= form.start_time.data:
            flash("End time must be after start time.", "danger")
            return render_template("organizer/edit_event.html", form=form, event=event)

        if _venue_conflict(form.venue_id.data, form.event_date.data, form.start_time.data, form.end_time.data, exclude_event_id=event.event_id):
            flash("This venue is already booked for an overlapping time slot on that date.", "danger")
            return render_template("organizer/edit_event.html", form=form, event=event)

        event.event_name = form.event_name.data.strip()
        event.description = form.description.data.strip() if form.description.data else None
        event.event_date = form.event_date.data
        event.start_time = form.start_time.data
        event.end_time = form.end_time.data
        event.capacity = form.capacity.data
        event.category_id = form.category_id.data
        event.venue_id = form.venue_id.data
        event.status = form.status.data
        db.session.commit()
        flash("Event updated successfully.", "success")
        return redirect(url_for("organizer.my_events"))

    return render_template("organizer/edit_event.html", form=form, event=event)


@organizer_bp.route("/events/<int:event_id>/publish", methods=["POST"])
@login_required
@role_required(ROLE_ORGANIZER)
def publish_event(event_id):
    event = _own_event_or_404(event_id)
    event.status = EVENT_PUBLISHED
    db.session.commit()
    flash("Event published.", "success")
    return redirect(url_for("organizer.my_events"))


@organizer_bp.route("/events/<int:event_id>/cancel", methods=["POST"])
@login_required
@role_required(ROLE_ORGANIZER)
def cancel_event(event_id):
    event = _own_event_or_404(event_id)
    event.status = EVENT_CANCELLED
    db.session.commit()
    flash("Event cancelled.", "info")
    return redirect(url_for("organizer.my_events"))


@organizer_bp.route("/events/<int:event_id>/delete", methods=["POST"])
@login_required
@role_required(ROLE_ORGANIZER)
def delete_event(event_id):
    event = _own_event_or_404(event_id)
    db.session.delete(event)
    db.session.commit()
    flash("Event deleted.", "info")
    return redirect(url_for("organizer.my_events"))


@organizer_bp.route("/events/<int:event_id>/schedule", methods=["GET", "POST"])
@login_required
@role_required(ROLE_ORGANIZER)
def manage_schedule(event_id):
    from models import Schedule

    event = _own_event_or_404(event_id)
    form = ScheduleForm()

    if form.validate_on_submit():
        if form.end_time.data <= form.start_time.data:
            flash("Activity end time must be after start time.", "danger")
        else:
            schedule = Schedule(
                event_id=event.event_id,
                activity_name=form.activity_name.data.strip(),
                description=form.description.data.strip() if form.description.data else None,
                start_time=form.start_time.data,
                end_time=form.end_time.data,
            )
            db.session.add(schedule)
            db.session.commit()
            flash("Schedule item added.", "success")
        return redirect(url_for("organizer.manage_schedule", event_id=event_id))

    schedules = event.schedules.order_by("start_time").all()
    return render_template("organizer/edit_event.html", form=None, event=event, schedules=schedules, schedule_form=form)


@organizer_bp.route("/registrations")
@login_required
@role_required(ROLE_ORGANIZER)
def registrations():
    event_id = request.args.get("event_id", type=int)
    search = request.args.get("q", "").strip()

    query = (
        db.session.query(Registration)
        .join(Event, Registration.event_id == Event.event_id)
        .filter(Event.organizer_id == current_user.user_id)
    )
    if event_id:
        query = query.filter(Event.event_id == event_id)
    if search:
        from models import User
        query = query.join(User, Registration.participant_id == User.user_id).filter(
            db.or_(User.name.ilike(f"%{search}%"), User.email.ilike(f"%{search}%"))
        )

    regs = query.order_by(Registration.registration_date.desc()).all()
    my_event_list = Event.query.filter_by(organizer_id=current_user.user_id).all()
    return render_template("organizer/registrations.html", registrations=regs, my_event_list=my_event_list, selected_event_id=event_id, search=search)


@organizer_bp.route("/attendance", methods=["GET"])
@login_required
@role_required(ROLE_ORGANIZER)
def attendance():
    event_id = request.args.get("event_id", type=int)
    my_event_list = Event.query.filter_by(organizer_id=current_user.user_id).order_by(Event.event_date.desc()).all()

    regs = []
    if event_id:
        event = _own_event_or_404(event_id)
        regs = (
            Registration.query.filter_by(event_id=event_id, status=REG_REGISTERED)
            .order_by(Registration.registration_date.asc())
            .all()
        )

    return render_template("organizer/attendance.html", my_event_list=my_event_list, selected_event_id=event_id, registrations=regs)


@organizer_bp.route("/attendance/<int:registration_id>/mark", methods=["POST"])
@login_required
@role_required(ROLE_ORGANIZER)
def mark_attendance(registration_id):
    registration = Registration.query.get_or_404(registration_id)
    event = Event.query.get_or_404(registration.event_id)
    if event.organizer_id != current_user.user_id:
        abort(403)

    status = request.form.get("status")
    if status not in (ATT_PRESENT, ATT_ABSENT):
        flash("Invalid attendance status.", "danger")
        return redirect(url_for("organizer.attendance", event_id=event.event_id))

    if registration.attendance:
        registration.attendance.attendance_status = status
    else:
        db.session.add(Attendance(registration_id=registration.registration_id, attendance_status=status))

    db.session.commit()
    flash("Attendance updated.", "success")
    return redirect(url_for("organizer.attendance", event_id=event.event_id))


@organizer_bp.route("/feedback")
@login_required
@role_required(ROLE_ORGANIZER)
def feedback():
    event_id = request.args.get("event_id", type=int)
    my_event_list = Event.query.filter_by(organizer_id=current_user.user_id).order_by(Event.event_date.desc()).all()

    query = (
        db.session.query(Feedback)
        .join(Event, Feedback.event_id == Event.event_id)
        .filter(Event.organizer_id == current_user.user_id)
    )
    if event_id:
        query = query.filter(Event.event_id == event_id)

    feedback_items = query.order_by(Feedback.submitted_at.desc()).all()
    return render_template("organizer/feedback.html", feedback_items=feedback_items, my_event_list=my_event_list, selected_event_id=event_id)
