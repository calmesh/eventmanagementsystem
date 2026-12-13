from datetime import date

from flask import Blueprint, render_template, request, redirect, url_for, flash, abort
from flask_login import login_required, current_user

from models import (
    db, User, Event, Category, Venue, Registration, Attendance, Feedback,
    ROLE_ADMIN, ROLE_ORGANIZER, ROLE_PARTICIPANT, EVENT_PUBLISHED, REG_REGISTERED,
)
from routes.decorators import role_required
from routes.forms import UserForm, CategoryForm, VenueForm, EventForm

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


@admin_bp.route("/dashboard")
@login_required
@role_required(ROLE_ADMIN)
def dashboard():
    total_users = User.query.count()
    total_organizers = User.query.filter_by(role=ROLE_ORGANIZER).count()
    total_participants = User.query.filter_by(role=ROLE_PARTICIPANT).count()
    total_events = Event.query.count()
    upcoming_events = Event.query.filter(Event.event_date >= date.today(), Event.status == EVENT_PUBLISHED).count()
    total_registrations = Registration.query.filter_by(status=REG_REGISTERED).count()
    total_venues = Venue.query.count()
    total_categories = Category.query.count()

    ratings = [r[0] for r in db.session.query(Feedback.rating).all()]
    avg_rating = round(sum(ratings) / len(ratings), 2) if ratings else None

    events_by_category = (
        db.session.query(Category.category_name, db.func.count(Event.event_id))
        .outerjoin(Event, Event.category_id == Category.category_id)
        .group_by(Category.category_name)
        .all()
    )

    stats = {
        "total_users": total_users,
        "total_organizers": total_organizers,
        "total_participants": total_participants,
        "total_events": total_events,
        "upcoming_events": upcoming_events,
        "total_registrations": total_registrations,
        "total_venues": total_venues,
        "total_categories": total_categories,
        "avg_rating": avg_rating,
    }

    return render_template("admin/dashboard.html", stats=stats, events_by_category=events_by_category)


# ---------------------------------------------------------------- Users ----
@admin_bp.route("/users")
@login_required
@role_required(ROLE_ADMIN)
def users():
    search = request.args.get("q", "").strip()
    role_filter = request.args.get("role", "").strip()

    query = User.query
    if search:
        like = f"%{search}%"
        query = query.filter(db.or_(User.name.ilike(like), User.email.ilike(like)))
    if role_filter in (ROLE_ADMIN, ROLE_ORGANIZER, ROLE_PARTICIPANT):
        query = query.filter(User.role == role_filter)

    user_list = query.order_by(User.created_at.desc()).all()
    return render_template("admin/users.html", users=user_list, search=search, role_filter=role_filter)


@admin_bp.route("/users/create", methods=["GET", "POST"])
@login_required
@role_required(ROLE_ADMIN)
def create_user():
    form = UserForm()
    if form.validate_on_submit():
        if not form.password.data:
            flash("Password is required for a new user.", "danger")
            return render_template("admin/user_form.html", form=form, mode="create")

        if User.query.filter_by(email=form.email.data.lower().strip()).first():
            flash("A user with this email already exists.", "danger")
            return render_template("admin/user_form.html", form=form, mode="create")

        user = User(
            name=form.name.data.strip(),
            email=form.email.data.lower().strip(),
            phone=form.phone.data.strip() if form.phone.data else None,
            role=form.role.data,
            status=form.status.data,
        )
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        flash("User created successfully.", "success")
        return redirect(url_for("admin.users"))

    return render_template("admin/user_form.html", form=form, mode="create")


@admin_bp.route("/users/<int:user_id>")
@login_required
@role_required(ROLE_ADMIN)
def user_detail(user_id):
    user = User.query.get_or_404(user_id)
    return render_template("admin/user_detail.html", user=user)


@admin_bp.route("/users/<int:user_id>/edit", methods=["GET", "POST"])
@login_required
@role_required(ROLE_ADMIN)
def edit_user(user_id):
    user = User.query.get_or_404(user_id)
    form = UserForm(obj=user)

    if form.validate_on_submit():
        email = form.email.data.lower().strip()
        conflict = User.query.filter(User.email == email, User.user_id != user_id).first()
        if conflict:
            flash("Another user already uses this email.", "danger")
            return render_template("admin/user_form.html", form=form, mode="edit", user=user)

        user.name = form.name.data.strip()
        user.email = email
        user.phone = form.phone.data.strip() if form.phone.data else None
        user.role = form.role.data
        user.status = form.status.data
        if form.password.data:
            user.set_password(form.password.data)
        db.session.commit()
        flash("User updated successfully.", "success")
        return redirect(url_for("admin.users"))

    return render_template("admin/user_form.html", form=form, mode="edit", user=user)


@admin_bp.route("/users/<int:user_id>/toggle-status", methods=["POST"])
@login_required
@role_required(ROLE_ADMIN)
def toggle_user_status(user_id):
    user = User.query.get_or_404(user_id)
    if user.user_id == current_user.user_id:
        flash("You cannot deactivate your own account.", "danger")
        return redirect(url_for("admin.users"))

    user.status = "INACTIVE" if user.status == "ACTIVE" else "ACTIVE"
    db.session.commit()
    flash(f"User is now {user.status}.", "success")
    return redirect(url_for("admin.users"))


@admin_bp.route("/users/<int:user_id>/delete", methods=["POST"])
@login_required
@role_required(ROLE_ADMIN)
def delete_user(user_id):
    user = User.query.get_or_404(user_id)
    if user.user_id == current_user.user_id:
        flash("You cannot delete your own account.", "danger")
        return redirect(url_for("admin.users"))

    db.session.delete(user)
    db.session.commit()
    flash("User deleted.", "info")
    return redirect(url_for("admin.users"))


# --------------------------------------------------------------- Events ----
@admin_bp.route("/events")
@login_required
@role_required(ROLE_ADMIN)
def events():
    search = request.args.get("q", "").strip()
    status = request.args.get("status", "").strip()

    query = Event.query
    if search:
        like = f"%{search}%"
        query = query.filter(db.or_(Event.event_name.ilike(like), Event.description.ilike(like)))
    if status:
        query = query.filter(Event.status == status)

    event_list = query.order_by(Event.event_date.desc()).all()
    return render_template("admin/events.html", events=event_list, search=search, status=status)


@admin_bp.route("/events/<int:event_id>")
@login_required
@role_required(ROLE_ADMIN)
def event_detail(event_id):
    event = Event.query.get_or_404(event_id)
    return render_template("admin/event_detail.html", event=event)


@admin_bp.route("/events/<int:event_id>/edit", methods=["GET", "POST"])
@login_required
@role_required(ROLE_ADMIN)
def edit_event(event_id):
    event = Event.query.get_or_404(event_id)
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
            return render_template("admin/event_form.html", form=form, event=event)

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
        return redirect(url_for("admin.events"))

    return render_template("admin/event_form.html", form=form, event=event)


@admin_bp.route("/events/<int:event_id>/delete", methods=["POST"])
@login_required
@role_required(ROLE_ADMIN)
def delete_event(event_id):
    event = Event.query.get_or_404(event_id)
    db.session.delete(event)
    db.session.commit()
    flash("Event deleted.", "info")
    return redirect(url_for("admin.events"))


# -------------------------------------------------------------- Venues -----
@admin_bp.route("/venues")
@login_required
@role_required(ROLE_ADMIN)
def venues():
    venue_list = Venue.query.order_by(Venue.venue_name).all()
    return render_template("admin/venues.html", venues=venue_list)


@admin_bp.route("/venues/create", methods=["GET", "POST"])
@login_required
@role_required(ROLE_ADMIN)
def create_venue():
    form = VenueForm()
    if form.validate_on_submit():
        venue = Venue(
            venue_name=form.venue_name.data.strip(),
            location=form.location.data.strip(),
            capacity=form.capacity.data,
            availability_status=form.availability_status.data,
        )
        db.session.add(venue)
        db.session.commit()
        flash("Venue created successfully.", "success")
        return redirect(url_for("admin.venues"))
    return render_template("admin/venue_form.html", form=form, mode="create")


@admin_bp.route("/venues/<int:venue_id>/edit", methods=["GET", "POST"])
@login_required
@role_required(ROLE_ADMIN)
def edit_venue(venue_id):
    venue = Venue.query.get_or_404(venue_id)
    form = VenueForm(obj=venue)
    if form.validate_on_submit():
        venue.venue_name = form.venue_name.data.strip()
        venue.location = form.location.data.strip()
        venue.capacity = form.capacity.data
        venue.availability_status = form.availability_status.data
        db.session.commit()
        flash("Venue updated successfully.", "success")
        return redirect(url_for("admin.venues"))
    return render_template("admin/venue_form.html", form=form, mode="edit", venue=venue)


@admin_bp.route("/venues/<int:venue_id>/delete", methods=["POST"])
@login_required
@role_required(ROLE_ADMIN)
def delete_venue(venue_id):
    venue = Venue.query.get_or_404(venue_id)
    if venue.events.count() > 0:
        flash("Cannot delete a venue that has events. Reassign or delete those events first.", "danger")
        return redirect(url_for("admin.venues"))
    db.session.delete(venue)
    db.session.commit()
    flash("Venue deleted.", "info")
    return redirect(url_for("admin.venues"))


# ----------------------------------------------------------- Categories ----
@admin_bp.route("/categories")
@login_required
@role_required(ROLE_ADMIN)
def categories():
    category_list = Category.query.order_by(Category.category_name).all()
    return render_template("admin/categories.html", categories=category_list)


@admin_bp.route("/categories/create", methods=["GET", "POST"])
@login_required
@role_required(ROLE_ADMIN)
def create_category():
    form = CategoryForm()
    if form.validate_on_submit():
        if Category.query.filter_by(category_name=form.category_name.data.strip()).first():
            flash("This category already exists.", "danger")
            return render_template("admin/category_form.html", form=form, mode="create")
        category = Category(
            category_name=form.category_name.data.strip(),
            description=form.description.data.strip() if form.description.data else None,
        )
        db.session.add(category)
        db.session.commit()
        flash("Category created successfully.", "success")
        return redirect(url_for("admin.categories"))
    return render_template("admin/category_form.html", form=form, mode="create")


@admin_bp.route("/categories/<int:category_id>/edit", methods=["GET", "POST"])
@login_required
@role_required(ROLE_ADMIN)
def edit_category(category_id):
    category = Category.query.get_or_404(category_id)
    form = CategoryForm(obj=category)
    if form.validate_on_submit():
        category.category_name = form.category_name.data.strip()
        category.description = form.description.data.strip() if form.description.data else None
        db.session.commit()
        flash("Category updated successfully.", "success")
        return redirect(url_for("admin.categories"))
    return render_template("admin/category_form.html", form=form, mode="edit", category=category)


@admin_bp.route("/categories/<int:category_id>/delete", methods=["POST"])
@login_required
@role_required(ROLE_ADMIN)
def delete_category(category_id):
    category = Category.query.get_or_404(category_id)
    if category.events.count() > 0:
        flash("Cannot delete a category that has events. Reassign or delete those events first.", "danger")
        return redirect(url_for("admin.categories"))
    db.session.delete(category)
    db.session.commit()
    flash("Category deleted.", "info")
    return redirect(url_for("admin.categories"))


# ------------------------------------------------------------- Registrations
@admin_bp.route("/registrations")
@login_required
@role_required(ROLE_ADMIN)
def registrations():
    search = request.args.get("q", "").strip()
    status = request.args.get("status", "").strip()

    query = db.session.query(Registration).join(User, Registration.participant_id == User.user_id).join(
        Event, Registration.event_id == Event.event_id
    )
    if search:
        like = f"%{search}%"
        query = query.filter(db.or_(User.name.ilike(like), User.email.ilike(like), Event.event_name.ilike(like)))
    if status:
        query = query.filter(Registration.status == status)

    reg_list = query.order_by(Registration.registration_date.desc()).all()
    return render_template("admin/registrations.html", registrations=reg_list, search=search, status=status)


# --------------------------------------------------------------- Attendance
@admin_bp.route("/attendance")
@login_required
@role_required(ROLE_ADMIN)
def attendance():
    records = (
        db.session.query(Attendance, Registration, Event, User)
        .join(Registration, Attendance.registration_id == Registration.registration_id)
        .join(Event, Registration.event_id == Event.event_id)
        .join(User, Registration.participant_id == User.user_id)
        .order_by(Attendance.marked_at.desc())
        .all()
    )
    return render_template("admin/attendance.html", records=records)


# ---------------------------------------------------------------- Feedback -
@admin_bp.route("/feedback")
@login_required
@role_required(ROLE_ADMIN)
def feedback():
    items = (
        db.session.query(Feedback, User, Event)
        .join(User, Feedback.participant_id == User.user_id)
        .join(Event, Feedback.event_id == Event.event_id)
        .order_by(Feedback.submitted_at.desc())
        .all()
    )
    ratings = [i[0].rating for i in items]
    avg_rating = round(sum(ratings) / len(ratings), 2) if ratings else None
    return render_template("admin/feedback.html", items=items, avg_rating=avg_rating)
