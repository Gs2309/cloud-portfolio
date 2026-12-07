
import os
from app.extensions import db

from flask import (
    render_template,
    current_app,
    send_from_directory,
    abort,
)

from app.public import public_bp
from app.models import Project, Certification, Skill, Profile, Journal


@public_bp.route("/")
def home():
    return render_template("public/home.html")


@public_bp.route("/skills")
def skills():
    skill_list = Skill.query.filter_by(
        is_visible=True
    ).order_by(
        Skill.category.asc(),
        Skill.display_order.asc(),
        Skill.id.asc()
    ).all()

    return render_template(
        "public/skills.html",
        skills=skill_list
    )


@public_bp.route("/projects")
def projects():
    project_list = Project.query.filter_by(
        is_active=True
    ).order_by(
        Project.display_order.asc(),
        Project.id.asc()
    ).all()

    return render_template(
        "public/projects.html",
        projects=project_list
    )


@public_bp.route("/project-images/<path:filename>")
def project_image(filename):
    upload_folder = os.path.join(
        current_app.instance_path, "uploads", "projects"
    )

    return send_from_directory(upload_folder, filename)


@public_bp.route("/certifications")
def certifications():
    certification_list = Certification.query.filter_by(
        is_visible=True
    ).order_by(
        Certification.display_order.asc(),
        Certification.id.asc()
    ).all()

    return render_template(
        "public/certifications.html",
        certifications=certification_list
    )


@public_bp.route("/certification-images/<path:filename>")
def certification_image(filename):
    upload_folder = os.path.join(
        current_app.instance_path, "uploads", "certifications"
    )

    return send_from_directory(upload_folder, filename)


# -------------------------
# PUBLIC PROFILE FILES
# -------------------------

@public_bp.route("/profile-images/<path:filename>")
def profile_image(filename):
    upload_folder = os.path.join(
        current_app.instance_path, "uploads", "profile"
    )

    return send_from_directory(upload_folder, filename)


@public_bp.route("/download-cv")
def download_cv():
    profile_record = Profile.query.first()

    if not profile_record or not profile_record.cv_file:
        abort(404)

    upload_folder = os.path.join(
        current_app.instance_path, "uploads", "profile"
    )

    return send_from_directory(
        upload_folder,
        profile_record.cv_file,
        as_attachment=True,
        download_name="Gagan_Singh_CV.pdf",
    )
# -------------------------
# PUBLIC TECH JOURNALS
# -------------------------

@public_bp.route("/journals")
def journals():
    journal_list = Journal.query.order_by(
        Journal.created_at.desc(),
        Journal.id.desc()
    ).all()

    return render_template(
        "public/journals.html",
        journals=journal_list
    )


@public_bp.route("/journals/<int:journal_id>")
def journal_detail(journal_id):
    journal = db.get_or_404(Journal, journal_id)

    return render_template(
        "public/journal_detail.html",
        journal=journal
    )

@public_bp.route("/contact")
def contact():
    return render_template("public/contact.html")