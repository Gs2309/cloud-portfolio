
from flask import Blueprint

public_bp = Blueprint("public", __name__)

from app.models.admin_user import AdminUser
from app.models.profile import Profile
from app.models.skill import Skill
from app.models.project import Project
from app.models.certification import Certification


@public_bp.context_processor
def inject_profile():
    return {
        "site_profile": Profile.query.first()
    }
