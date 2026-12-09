from decimal import Decimal

from flask import Blueprint, render_template, redirect, url_for, flash, abort
from flask_login import login_required, current_user
from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, DecimalField, IntegerField, SubmitField
from wtforms.validators import DataRequired, Length, NumberRange

from app.extensions import db
from app.models import Service

admin = Blueprint("admin", __name__, url_prefix="/admin")

def admin_required():
    if not current_user.is_authenticated or current_user.role != "admin":
        abort(403)


class ServiceForm(FlaskForm):
    name = StringField(
        "Nome do serviço",
        validators=[
            DataRequired(),
            Length(min=2, max=120)
        ]
    )

    description = TextAreaField(
        "Descrição",
        validators=[Length(max=1000)]
    )

    price = DecimalField(
        "Preço",
        places=2,
        validators=[
            DataRequired(),
            NumberRange(min=Decimal("0.01"))
        ]
    )

    duration_minutes = IntegerField(
        "Duração em minutos",
        validators=[
            DataRequired(),
            NumberRange(min=5, max=480)
        ]
    )

    submit = SubmitField("Cadastrar serviço")

@admin.route("/servicos", methods=["GET", "POST"])
@login_required
def services():
    admin_required()

    form = ServiceForm()

    if form.validate_on_submit():
        service = Service(
            name=form.name.data.strip(),
            description=form.description.data.strip() or None,
            price=form.price.data,
            duration_minutes=form.duration_minutes.data
        )

        db.session.add(service)
        db.session.commit()

        flash("Serviço cadastrado com sucesso!", "success")

        return redirect(url_for("admin.services"))

    services_list = Service.query.order_by(Service.name.asc()).all()

    return render_template(
        "admin/services.html",
        form=form,
        services=services_list
    )