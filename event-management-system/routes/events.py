from datetime import date, datetime

from flask import Blueprint, render_template, request, redirect, url_for, flash, abort
from flask_login import login_required, current_user
from sqlalchemy import or_
from sqlalchemy.exc import IntegrityError

from models import (
    db, Event, Category, Venue, Registration, Feedback,
    EVENT_PUBLISHED, EVENT_CANCELLED, REG_REGISTERED, REG_CANCELLED, ROLE_PARTICIPANT
)
from routes.decorators import role_required
from routes.forms import FeedbackForm

events_bp = Blueprint("events", __name__)


@events_bp.route("/events")
def list_events():
    query = Event.query.filter(Event.status == EVENT_PUBLISHED)

    search = request.args.get("q", "").strip()
    if search:
        like = f"%{search}%"
        query = query.filter(or_(Event.event_name.ilike(like), Event.description.ilike(like)))

    category_id = request.args.get("category_id", type=int)
    if category_id:
        query = query.filter(Event.category_id == category_id)

    venue_id = request.args.get("venue_id", type=int)
    if venue_id:
        query = query.filter(Event.venue_id == venue_id)

    event_date = request.args.get("event_date", "").strip()
    if event_date:
        try:
            parsed_date = datetime.strptime(event_date, "%Y-%m-%d").date()
            query = query.filter(Event.event_date == parsed_date)
        except ValueError:
            flash("Invalid date filter ignored.", "warning")

    # Only show today and future events to participants by default
    query = query.filter(Event.event_date >= date.today())

    events = query.order_by(Event.event_date.asc()).all()
    categories = Category.query.order_by(Category.category_name).all()
    venues = Venue.query.order_by(Venue.venue_name).all()

    return render_template(
        "events.html",
        events=events,
        categories=categories,
        venues=venues,
        search=search,
        selected_category=category_id,
        selected_venue=venue_id,
        selected_date=event_date,
    )


@events_bp.route("/events/<int:event_id>")
def event_details(event_id):
    event = Event.query.get_or_404(event_id)

    # Non-published events are only visible to the organizer who owns them or an admin
    if event.status != EVENT_PUBLISHED:
        if not current_user.is_authenticated:
            abort(404)
        is_owner = current_user.role == "ORGANIZER" and event.organizer_id == current_user.user_id
        is_admin = current_user.role == "ADMIN"
        if not (is_owner or is_admin):
            abort(404)

    user_registration = None
    user_feedback = None
    if current_user.is_authenticated and current_user.role == ROLE_PARTICIPANT:
        user_registration = Registration.query.filter_by(
            participant_id=current_user.user_id, event_id=event.event_id
        ).first()
        user_feedback = Feedback.query.filter_by(
            participant_id=current_user.user_id, event_id=event.event_id
        ).first()

    schedules = event.schedules.order_by("start_time").all()

    return render_template(
        "event_details.html",
        event=event,
        schedules=schedules,
        user_registration=user_registration,
        user_feedback=user_feedback,
    )


@events_bp.route("/events/<int:event_id>/register", methods=["POST"])
@login_required
@role_required(ROLE_PARTICIPANT)
def register_for_event(event_id):
    event = Event.query.get_or_404(event_id)

    if event.status != EVENT_PUBLISHED:
        flash("This event is not open for registration.", "danger")
        return redirect(url_for("events.event_details", event_id=event_id))

    if event.event_date < date.today():
        flash("This event has already taken place.", "danger")
        return redirect(url_for("events.event_details", event_id=event_id))

    try:
        # Use a transaction with a row lock on the event to avoid overbooking
        # under concurrent registration attempts.
        locked_event = (
            db.session.query(Event)
            .filter_by(event_id=event_id)
            .with_for_update()
            .one()
        )

        existing = Registration.query.filter_by(
            participant_id=current_user.user_id, event_id=event_id
        ).first()

        if existing and existing.status == REG_REGISTERED:
            flash("You are already registered for this event.", "warning")
            db.session.rollback()
            return redirect(url_for("events.event_details", event_id=event_id))

        active_count = Registration.query.filter_by(
            event_id=event_id, status=REG_REGISTERED
        ).count()

        if active_count >= locked_event.capacity:
            flash("Event is full.", "danger")
            db.session.rollback()
            return redirect(url_for("events.event_details", event_id=event_id))

        if existing and existing.status == REG_CANCELLED:
            existing.status = REG_REGISTERED
            existing.registration_date = datetime.utcnow()
        else:
            existing = Registration(
                participant_id=current_user.user_id,
                event_id=event_id,
                status=REG_REGISTERED,
            )
            db.session.add(existing)

        db.session.commit()
        flash("Registration successful.", "success")
    except IntegrityError:
        db.session.rollback()
        flash("You are already registered for this event.", "warning")
    except Exception:
        db.session.rollback()
        flash("Could not complete registration. Please try again.", "danger")

    return redirect(url_for("events.event_details", event_id=event_id))


@events_bp.route("/events/<int:event_id>/cancel-registration", methods=["POST"])
@login_required
@role_required(ROLE_PARTICIPANT)
def cancel_registration(event_id):
    registration = Registration.query.filter_by(
        participant_id=current_user.user_id, event_id=event_id
    ).first_or_404()

    if registration.status == REG_CANCELLED:
        flash("Registration is already cancelled.", "info")
    else:
        registration.status = REG_CANCELLED
        db.session.commit()
        flash("Registration cancelled.", "success")

    return redirect(url_for("events.event_details", event_id=event_id))


@events_bp.route("/events/<int:event_id>/feedback", methods=["POST"])
@login_required
@role_required(ROLE_PARTICIPANT)
def submit_feedback(event_id):
    event = Event.query.get_or_404(event_id)

    registration = Registration.query.filter_by(
        participant_id=current_user.user_id, event_id=event_id, status=REG_REGISTERED
    ).first()
    if registration is None:
        flash("You can only leave feedback for events you registered for.", "danger")
        return redirect(url_for("events.event_details", event_id=event_id))

    form = FeedbackForm()
    if not form.validate_on_submit():
        flash("Please provide a valid rating between 1 and 5.", "danger")
        return redirect(url_for("events.event_details", event_id=event_id))

    existing = Feedback.query.filter_by(participant_id=current_user.user_id, event_id=event_id).first()
    if existing:
        flash("You have already submitted feedback for this event.", "warning")
        return redirect(url_for("events.event_details", event_id=event_id))

    try:
        feedback = Feedback(
            participant_id=current_user.user_id,
            event_id=event_id,
            rating=int(form.rating.data),
            comment=form.comment.data.strip() if form.comment.data else None,
        )
        db.session.add(feedback)
        db.session.commit()
        flash("Thank you for your feedback!", "success")
    except IntegrityError:
        db.session.rollback()
        flash("You have already submitted feedback for this event.", "warning")

    return redirect(url_for("events.event_details", event_id=event_id))
