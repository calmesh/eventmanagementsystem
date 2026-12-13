import os

from flask import Flask, render_template
from flask_login import LoginManager
from flask_wtf import CSRFProtect

from config import Config
from models import db, User


login_manager = LoginManager()
csrf = CSRFProtect()


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    csrf.init_app(app)

    login_manager.init_app(app)
    login_manager.login_view = "auth.login"
    login_manager.login_message = "Please log in to access this page."
    login_manager.login_message_category = "warning"

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))

    # Register blueprints
    from routes.auth import auth_bp
    from routes.admin import admin_bp
    from routes.organizer import organizer_bp
    from routes.participant import participant_bp
    from routes.events import events_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(organizer_bp)
    app.register_blueprint(participant_bp)
    app.register_blueprint(events_bp)

    # Public "/" and "/about" routes
    @app.route("/")
    def home():
        from models import Event, Category, EVENT_PUBLISHED, User as UserModel, Registration
        from datetime import date

        upcoming_events = (
            Event.query.filter(Event.status == EVENT_PUBLISHED, Event.event_date >= date.today())
            .order_by(Event.event_date.asc())
            .limit(6)
            .all()
        )
        categories = Category.query.limit(8).all()
        stats = {
            "total_events": Event.query.filter_by(status=EVENT_PUBLISHED).count(),
            "total_users": UserModel.query.count(),
            "total_registrations": Registration.query.count(),
            "total_categories": Category.query.count(),
        }
        return render_template("home.html", upcoming_events=upcoming_events, categories=categories, stats=stats)

    @app.route("/about")
    def about():
        return render_template("about.html")

    # Error handlers
    @app.errorhandler(403)
    def forbidden(e):
        return render_template("403.html"), 403

    @app.errorhandler(404)
    def not_found(e):
        return render_template("404.html"), 404

    @app.errorhandler(500)
    def server_error(e):
        db.session.rollback()
        return render_template("500.html"), 500

    # Inject a couple of helpers into every template
    @app.context_processor
    def inject_globals():
        from datetime import datetime as dt
        return {"current_year": dt.utcnow().year}

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=app.config.get("DEBUG", False))
