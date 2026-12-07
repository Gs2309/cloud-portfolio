
from datetime import datetime, timezone

from app.extensions import db


class Profile(db.Model):

    __tablename__ = "profiles"

    id = db.Column(db.Integer, primary_key=True)

    full_name = db.Column(db.String(120), nullable=False)
    professional_title = db.Column(db.String(150), nullable=False)

    headline = db.Column(db.String(300))
    about = db.Column(db.Text)

    profile_image = db.Column(db.String(255))
    cv_file = db.Column(db.String(255))

    linkedin_url = db.Column(db.String(255))
    github_url = db.Column(db.String(255))

    updated_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )