from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user

from models import db, User, ROLE_ADMIN, ROLE_ORGANIZER, ROLE_PARTICIPANT
from routes.forms import LoginForm, RegisterForm

auth_bp = Blueprint("auth", __name__)


def _redirect_for_role(role):
    if role == ROLE_ADMIN:
        return redirect(url_for("admin.dashboard"))
    if role == ROLE_ORGANIZER:
        return redirect(url_for("organizer.dashboard"))
    return redirect(url_for("participant.dashboard"))


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return _redirect_for_role(current_user.role)

    form = RegisterForm()
    if form.validate_on_submit():
        existing = User.query.filter_by(email=form.email.data.lower().strip()).first()
        if existing:
            flash("An account with this email already exists.", "danger")
            return render_template("register.html", form=form)

        user = User(
            name=form.name.data.strip(),
            email=form.email.data.lower().strip(),
            phone=form.phone.data.strip() if form.phone.data else None,
            role=form.role.data,
            status="ACTIVE",
        )
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()

        flash("Registration successful. Please log in.", "success")
        return redirect(url_for("auth.login"))

    return render_template("register.html", form=form)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return _redirect_for_role(current_user.role)

    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data.lower().strip()).first()
        if user is None or not user.check_password(form.password.data):
            flash("Invalid credentials.", "danger")
            return render_template("login.html", form=form)

        if not user.is_active_user:
            flash("Your account has been deactivated. Contact the administrator.", "danger")
            return render_template("login.html", form=form)

        login_user(user)
        flash(f"Welcome back, {user.name}!", "success")

        next_page = request.args.get("next")
        if next_page:
            return redirect(next_page)
        return _redirect_for_role(user.role)

    return render_template("login.html", form=form)


@auth_bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("You have been logged out.", "info")
    return redirect(url_for("auth.login"))
