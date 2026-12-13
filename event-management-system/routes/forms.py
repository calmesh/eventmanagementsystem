from flask_wtf import FlaskForm
from wtforms import (
    StringField, PasswordField, TextAreaField, SelectField, IntegerField,
    DateField, TimeField, FloatField
)
from wtforms.validators import (
    DataRequired, Email, Length, EqualTo, NumberRange, Optional, Regexp
)


class LoginForm(FlaskForm):
    email = StringField("Email", validators=[DataRequired(), Email()])
    password = PasswordField("Password", validators=[DataRequired()])


class RegisterForm(FlaskForm):
    name = StringField("Full Name", validators=[DataRequired(), Length(min=2, max=120)])
    email = StringField("Email", validators=[DataRequired(), Email(), Length(max=150)])
    phone = StringField(
        "Phone",
        validators=[Optional(), Regexp(r"^\+?[0-9\-\s]{7,20}$", message="Enter a valid phone number")],
    )
    role = SelectField(
        "Register as",
        choices=[("PARTICIPANT", "Participant"), ("ORGANIZER", "Organizer")],
        validators=[DataRequired()],
    )
    password = PasswordField(
        "Password",
        validators=[DataRequired(), Length(min=8, message="Password must be at least 8 characters")],
    )
    confirm_password = PasswordField(
        "Confirm Password",
        validators=[DataRequired(), EqualTo("password", message="Passwords must match")],
    )


class CategoryForm(FlaskForm):
    category_name = StringField("Category Name", validators=[DataRequired(), Length(max=100)])
    description = TextAreaField("Description", validators=[Optional(), Length(max=1000)])


class VenueForm(FlaskForm):
    venue_name = StringField("Venue Name", validators=[DataRequired(), Length(max=150)])
    location = StringField("Location", validators=[DataRequired(), Length(max=255)])
    capacity = IntegerField("Capacity", validators=[DataRequired(), NumberRange(min=1)])
    availability_status = SelectField(
        "Availability", choices=[("AVAILABLE", "Available"), ("UNAVAILABLE", "Unavailable")]
    )


class EventForm(FlaskForm):
    event_name = StringField("Event Name", validators=[DataRequired(), Length(max=200)])
    description = TextAreaField("Description", validators=[Optional(), Length(max=3000)])
    event_date = DateField("Event Date", validators=[DataRequired()])
    start_time = TimeField("Start Time", validators=[DataRequired()])
    end_time = TimeField("End Time", validators=[DataRequired()])
    capacity = IntegerField("Capacity", validators=[DataRequired(), NumberRange(min=1)])
    category_id = SelectField("Category", coerce=int, validators=[DataRequired()])
    venue_id = SelectField("Venue", coerce=int, validators=[DataRequired()])
    status = SelectField(
        "Status",
        choices=[("DRAFT", "Draft"), ("PUBLISHED", "Published"), ("CANCELLED", "Cancelled"), ("COMPLETED", "Completed")],
    )


class UserForm(FlaskForm):
    name = StringField("Full Name", validators=[DataRequired(), Length(max=120)])
    email = StringField("Email", validators=[DataRequired(), Email(), Length(max=150)])
    phone = StringField("Phone", validators=[Optional(), Length(max=20)])
    role = SelectField(
        "Role", choices=[("ADMIN", "Admin"), ("ORGANIZER", "Organizer"), ("PARTICIPANT", "Participant")]
    )
    status = SelectField("Status", choices=[("ACTIVE", "Active"), ("INACTIVE", "Inactive")])
    password = PasswordField(
        "Password (leave blank to keep unchanged when editing)",
        validators=[Optional(), Length(min=8, message="Password must be at least 8 characters")],
    )


class FeedbackForm(FlaskForm):
    rating = SelectField("Rating", choices=[(str(i), f"{i} star{'s' if i > 1 else ''}") for i in range(1, 6)], validators=[DataRequired()])
    comment = TextAreaField("Comment", validators=[Optional(), Length(max=1000)])


class ScheduleForm(FlaskForm):
    activity_name = StringField("Activity", validators=[DataRequired(), Length(max=150)])
    description = TextAreaField("Description", validators=[Optional(), Length(max=1000)])
    start_time = TimeField("Start Time", validators=[DataRequired()])
    end_time = TimeField("End Time", validators=[DataRequired()])
