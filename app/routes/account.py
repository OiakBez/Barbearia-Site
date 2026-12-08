from flask import Blueprint, render_template, redirect, url_for
from flask_login import login_required, current_user
from flask_wtf import FlaskForm

account = Blueprint("account", __name__, url_prefix="/minha-conta")

class LogoutForm(FlaskForm):
    pass

@account.route("/")
@login_required
def dashboard():
    appointments = sorted(
        current_user.appointments,
        key=lambda appointment: appointment.scheduled_at,
        reverse=True
    )

    logout_form = LogoutForm()

    return render_template(
        "account/dashboard.html",
        appointments=appointments,
        logout_form=logout_form
    )