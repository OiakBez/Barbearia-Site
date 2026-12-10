
from decimal import Decimal

from flask import Blueprint, render_template, redirect, url_for, flash, abort
from flask_login import login_required, current_user
from flask_wtf import FlaskForm
from wtforms import (
    StringField,
    TextAreaField,
    DecimalField,
    IntegerField,
    PasswordField,
    SubmitField
)
from wtforms.validators import (
    DataRequired,
    Length,
    NumberRange
)

from app.extensions import db
from app.models import Service, Professional, User


admin = Blueprint("admin", __name__, url_prefix="/admin")


def admin_required():
    if not current_user.is_authenticated or current_user.role != "admin":
        abort(403)

class ServiceForm(FlaskForm):

    name = StringField(
        "Nome do serviço",
        validators=[DataRequired(), Length(min=2, max=120)]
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

class ProfessionalForm(FlaskForm):

    name = StringField(
        "Nome completo",
        validators=[DataRequired(), Length(min=2, max=120)]
    )

    email = StringField(
        "E-mail",
        validators=[DataRequired(), Length(max=150)]
    )

    password = PasswordField(
        "Senha inicial",
        validators=[DataRequired(), Length(min=8)]
    )

    specialty = StringField(
        "Especialidade",
        validators=[Length(max=100)]
    )

    bio = TextAreaField(
        "Biografia",
        validators=[Length(max=1000)]
    )

    submit = SubmitField("Cadastrar profissional")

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

@admin.route("/profissionais", methods=["GET", "POST"])
@login_required
def professionals():

    admin_required()

    form = ProfessionalForm()

    if form.validate_on_submit():

        name = form.name.data.strip()
        email = form.email.data.strip().lower()

        if "@" not in email or "." not in email.split("@")[-1]:
            flash("Digite um endereço de e-mail válido.", "error")

        elif User.query.filter_by(email=email).first():

            flash("Este e-mail já está cadastrado.", "error")

        else:

            user = User(
                name=name,
                email=email,
                role="professional"
            )

            user.set_password(form.password.data)

            professional = Professional(
                user=user,
                specialty=form.specialty.data.strip() or None,
                bio=form.bio.data.strip() or None
            )

            db.session.add(user)
            db.session.add(professional)
            db.session.commit()

            flash("Profissional cadastrado com sucesso!", "success")

            return redirect(url_for("admin.professionals"))

    professionals_list = (
        Professional.query
        .join(Professional.user)
        .order_by(User.name.asc())
        .all()
    )

    return render_template(
        "admin/professionals.html",
        form=form,
        professionals=professionals_list
    )
