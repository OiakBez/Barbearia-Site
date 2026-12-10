
from datetime import datetime

from app.extensions import db


class ProfessionalSchedule(db.Model):

    __tablename__ = "professional_schedules"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    professional_id = db.Column(
        db.Integer,
        db.ForeignKey("professionals.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    # Segunda-feira = 0; domingo = 6
    weekday = db.Column(
        db.Integer,
        nullable=False
    )

    start_time = db.Column(
        db.Time,
        nullable=False
    )

    end_time = db.Column(
        db.Time,
        nullable=False
    )

    is_active = db.Column(
        db.Boolean,
        nullable=False,
        default=True
    )

    created_at = db.Column(
        db.DateTime,
        nullable=False,
        default=datetime.utcnow
    )

    professional = db.relationship(
        "Professional",
        back_populates="schedules"
    )

    __table_args__ = (
        db.CheckConstraint(
            "weekday >= 0 AND weekday <= 6",
            name="check_schedule_weekday"
        ),
        db.CheckConstraint(
            "end_time > start_time",
            name="check_schedule_time"
        ),
    )

    def __repr__(self):
        return (
            f"<ProfessionalSchedule "
            f"professional={self.professional_id} "
            f"weekday={self.weekday}>"
        )
