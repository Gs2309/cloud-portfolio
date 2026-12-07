
from datetime import datetime, timezone

from app.extensions import db


class Certification(db.Model):
    __tablename__ = "certifications"

    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(db.String(150), nullable=False)
    issuer = db.Column(db.String(150), nullable=False)

    status = db.Column(
        db.String(30),
        default="Certified",
        nullable=False
    )

    certificate_image = db.Column(db.String(255))

    display_order = db.Column(
        db.Integer,
        default=0,
        nullable=False
    )

    is_visible = db.Column(
        db.Boolean,
        default=True,
        nullable=False
    )

    created_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    def __repr__(self):
        return f"<Certification {self.name}>"
