import os
import uuid

from flask import (
    render_template,
    request,
    redirect,
    url_for,
    flash,
    current_app,
    send_from_directory,
)
from flask_login import login_required
from sqlalchemy import func
from werkzeug.utils import secure_filename

from app.admin import admin_bp
from app.extensions import db
from app.models import Project, Skill, Certification, Profile, Journal


# -------------------------
# ADMIN ROOT REDIRECT
# -------------------------

@admin_bp.route("/")
def admin_root():
    return redirect(url_for("auth.login"))

ALLOWED_IMAGE_EXTENSIONS = {"png", "jpg", "jpeg", "webp", "gif"}
CERTIFICATION_STATUSES = {"Certified", "In Progress", "Expired"}


def allowed_image(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in ALLOWED_IMAGE_EXTENSIONS
    )


def save_image(file, folder_name):
    if not file or not file.filename:
        return None

    if not allowed_image(file.filename):
        raise ValueError(
            "Unsupported image format. Use PNG, JPG, JPEG, WEBP or GIF."
        )

    original_name = secure_filename(file.filename)
    extension = original_name.rsplit(".", 1)[1].lower()
    filename = f"{uuid.uuid4().hex}.{extension}"

    upload_folder = os.path.join(
        current_app.instance_path, "uploads", folder_name
    )
    os.makedirs(upload_folder, exist_ok=True)

    file.save(os.path.join(upload_folder, filename))
    return filename


def delete_image(filename, folder_name):
    if not filename:
        return

    upload_folder = os.path.join(
        current_app.instance_path, "uploads", folder_name
    )
    image_path = os.path.join(upload_folder, filename)

    if os.path.isfile(image_path):
        os.remove(image_path)


# Project image helpers retained for compatibility
def save_project_image(file):
    return save_image(file, "projects")


def delete_project_image(filename):
    delete_image(filename, "projects")


# Certification image helpers
def save_certification_image(file):
    return save_image(file, "certifications")


def delete_certification_image(filename):
    delete_image(filename, "certifications")


# -------------------------
# DASHBOARD
# -------------------------

@admin_bp.route("/dashboard")
@login_required
def dashboard():
    return render_template(
        "admin/dashboard.html",
        project_count=Project.query.count(),
        skill_count=Skill.query.count(),
        certification_count=Certification.query.count(),
    )

def validate_project(title, description, display_order, current_project=None):
    if not title or not description:
        return "Project title and description are required."

    if len(title) > 150:
        return "Project title must not exceed 150 characters."

    duplicate_title = Project.query.filter(
        func.lower(Project.title) == title.lower()
    )

    duplicate_order = Project.query.filter(
        Project.display_order == display_order
    )

    if current_project:
        duplicate_title = duplicate_title.filter(
            Project.id != current_project.id
        )
        duplicate_order = duplicate_order.filter(
            Project.id != current_project.id
        )

    if duplicate_title.first():
        return "A project with this title already exists."

    if duplicate_order.first():
        return "This display order is already assigned to another project."

    return None

# -------------------------
# PROJECT MANAGEMENT
# -------------------------

@admin_bp.route("/projects")
@login_required
def projects():
    search = request.args.get("search", "").strip()

    query = Project.query

    if search:
        query = query.filter(Project.title.ilike(f"%{search}%"))

    project_list = query.order_by(
        Project.display_order.asc(),
        Project.id.asc()
    ).all()

    return render_template(
        "admin/projects.html",
        projects=project_list,
        search=search,
        total_count=Project.query.count(),
        active_count=Project.query.filter_by(is_active=True).count(),
        inactive_count=Project.query.filter_by(is_active=False).count(),
    )


@admin_bp.route("/projects/new", methods=["GET", "POST"])
@login_required
def new_project():
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        tech_stack = request.form.get("tech_stack", "").strip()
        url = request.form.get("url", "").strip()
        is_active = request.form.get("is_active") == "on"

        try:
            raw_order = request.form.get("display_order", "0").strip()
            if not raw_order or not raw_order.isdigit():
                raise ValueError
            display_order = int(raw_order)
        except (ValueError, TypeError):
            flash("Display order must be zero or a positive integer.", "error")
            return render_template("admin/project_form.html", project=None)

        error = validate_project(title, description, display_order)
        if error:
            flash(error, "error")
            return render_template("admin/project_form.html", project=None)

        try:
            thumbnail = save_project_image(request.files.get("thumbnail"))
        except ValueError as error:
            flash(str(error), "error")
            return render_template("admin/project_form.html", project=None)

        project = Project(
            title=title,
            description=description,
            tech_stack=tech_stack or None,
            thumbnail=thumbnail,
            url=url or None,
            is_active=is_active,
            display_order=display_order,
        )

        db.session.add(project)
        db.session.commit()

        flash("Project added successfully.", "success")
        return redirect(url_for("admin.projects"))

    return render_template("admin/project_form.html", project=None)



@admin_bp.route("/projects/<int:project_id>/edit", methods=["GET", "POST"])
@login_required
def edit_project(project_id):
    project = db.get_or_404(Project, project_id)

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        tech_stack = request.form.get("tech_stack", "").strip()
        url = request.form.get("url", "").strip()

        try:
            raw_order = request.form.get("display_order", "0").strip()
            if not raw_order or not raw_order.isdigit():
                raise ValueError
            display_order = int(raw_order)
        except (ValueError, TypeError):
            flash("Display order must be zero or a positive integer.", "error")
            return render_template("admin/project_form.html", project=project)

        error = validate_project(
            title,
            description,
            display_order,
            current_project=project,
        )
        if error:
            flash(error, "error")
            return render_template("admin/project_form.html", project=project)

        try:
            new_image = save_project_image(request.files.get("thumbnail"))
        except ValueError as error:
            flash(str(error), "error")
            return render_template("admin/project_form.html", project=project)

        old_image = project.thumbnail
        if new_image:
            project.thumbnail = new_image

        project.title = title
        project.description = description
        project.tech_stack = tech_stack or None
        project.url = url or None
        project.is_active = request.form.get("is_active") == "on"
        project.display_order = display_order

        db.session.commit()

        if new_image:
            delete_project_image(old_image)

        flash("Project updated successfully.", "success")
        return redirect(url_for("admin.projects"))

    return render_template("admin/project_form.html", project=project)



@admin_bp.route("/projects/<int:project_id>/delete", methods=["POST"])
@login_required
def delete_project(project_id):
    project = db.get_or_404(Project, project_id)
    old_image = project.thumbnail

    db.session.delete(project)
    db.session.commit()

    delete_project_image(old_image)

    flash("Project deleted successfully.", "success")
    return redirect(url_for("admin.projects"))


@admin_bp.route("/projects/<int:project_id>/toggle", methods=["POST"])
@login_required
def toggle_project(project_id):
    project = db.get_or_404(Project, project_id)
    project.is_active = not project.is_active

    db.session.commit()

    flash("Project status updated.", "success")
    return redirect(url_for("admin.projects"))


@admin_bp.route("/project-uploads/<path:filename>")
@login_required
def project_upload(filename):
    upload_folder = os.path.join(
        current_app.instance_path, "uploads", "projects"
    )
    return send_from_directory(upload_folder, filename)


def validate_certification(name, issuer, status, display_order, current_certification=None):
    """Validate certification fields and certification-specific uniqueness."""

    if not name or not issuer:
        return "Certification name and issuer are required."

    if len(name) > 150 or len(issuer) > 150:
        return "Certification name and issuer must not exceed 150 characters."

    if status not in CERTIFICATION_STATUSES:
        return "Please select a valid certification status."

    if display_order < 0:
        return "Display order must be zero or a positive integer."

    duplicate_name_issuer = Certification.query.filter(
        func.lower(Certification.name) == name.lower(),
        func.lower(Certification.issuer) == issuer.lower(),
    )
    duplicate_order = Certification.query.filter(
        Certification.display_order == display_order
    )

    if current_certification:
        duplicate_name_issuer = duplicate_name_issuer.filter(
            Certification.id != current_certification.id
        )
        duplicate_order = duplicate_order.filter(
            Certification.id != current_certification.id
        )

    if duplicate_name_issuer.first():
        return "This certification already exists for the selected issuer."

    if duplicate_order.first():
        return "This display order is already assigned to another certification."

    return None


# -------------------------
# CERTIFICATION MANAGEMENT
# -------------------------

@admin_bp.route("/certifications")
@login_required
def certifications():
    certification_list = Certification.query.order_by(
        Certification.display_order.asc(),
        Certification.id.asc()
    ).all()

    return render_template(
        "admin/certifications.html",
        certifications=certification_list,
        total_count=Certification.query.count(),
        active_count=Certification.query.filter_by(is_visible=True).count(),
        inactive_count=Certification.query.filter_by(is_visible=False).count(),
    )


@admin_bp.route("/certifications/new", methods=["GET", "POST"])
@login_required
def new_certification():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        issuer = request.form.get("issuer", "").strip()
        status = request.form.get("status", "Certified").strip()
        is_visible = request.form.get("is_visible") == "on"

        try:
            raw_order = request.form.get("display_order", "0").strip()
            if not raw_order or not raw_order.isdigit():
                raise ValueError
            display_order = int(raw_order)
        except (ValueError, TypeError):
            flash("Display order must be zero or a positive integer.", "error")
            return render_template(
                "admin/certification_form.html",
                certification=None,
                statuses=CERTIFICATION_STATUSES,
            )

        error = validate_certification(name, issuer, status, display_order)
        if error:
            flash(error, "error")
            return render_template(
                "admin/certification_form.html",
                certification=None,
                statuses=CERTIFICATION_STATUSES,
            )

        try:
            certificate_image = save_certification_image(
                request.files.get("certificate_image")
            )
        except ValueError as error:
            flash(str(error), "error")
            return render_template(
                "admin/certification_form.html",
                certification=None,
                statuses=CERTIFICATION_STATUSES,
            )

        certification = Certification(
            name=name,
            issuer=issuer,
            status=status,
            certificate_image=certificate_image,
            display_order=display_order,
            is_visible=is_visible,
        )

        db.session.add(certification)
        db.session.commit()

        flash("Certification added successfully.", "success")
        return redirect(url_for("admin.certifications"))

    return render_template(
        "admin/certification_form.html",
        certification=None,
        statuses=CERTIFICATION_STATUSES,
    )


@admin_bp.route(
    "/certifications/<int:certification_id>/edit",
    methods=["GET", "POST"]
)
@login_required
def edit_certification(certification_id):
    certification = db.get_or_404(Certification, certification_id)

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        issuer = request.form.get("issuer", "").strip()
        status = request.form.get("status", "").strip()

        try:
            raw_order = request.form.get("display_order", "0").strip()
            if not raw_order or not raw_order.isdigit():
                raise ValueError
            display_order = int(raw_order)
        except (ValueError, TypeError):
            flash("Display order must be zero or a positive integer.", "error")
            return render_template(
                "admin/certification_form.html",
                certification=certification,
                statuses=CERTIFICATION_STATUSES,
            )

        error = validate_certification(
            name,
            issuer,
            status,
            display_order,
            current_certification=certification,
        )
        if error:
            flash(error, "error")
            return render_template(
                "admin/certification_form.html",
                certification=certification,
                statuses=CERTIFICATION_STATUSES,
            )

        try:
            new_image = save_certification_image(
                request.files.get("certificate_image")
            )
        except ValueError as error:
            flash(str(error), "error")
            return render_template(
                "admin/certification_form.html",
                certification=certification,
                statuses=CERTIFICATION_STATUSES,
            )

        old_image = certification.certificate_image
        if new_image:
            certification.certificate_image = new_image

        certification.name = name
        certification.issuer = issuer
        certification.status = status
        certification.display_order = display_order
        certification.is_visible = request.form.get("is_visible") == "on"

        db.session.commit()

        if new_image:
            delete_certification_image(old_image)

        flash("Certification updated successfully.", "success")
        return redirect(url_for("admin.certifications"))

    return render_template(
        "admin/certification_form.html",
        certification=certification,
        statuses=CERTIFICATION_STATUSES,
    )



@admin_bp.route(
    "/certifications/<int:certification_id>/delete",
    methods=["POST"]
)
@login_required
def delete_certification(certification_id):
    certification = db.get_or_404(Certification, certification_id)
    old_image = certification.certificate_image

    db.session.delete(certification)
    db.session.commit()

    delete_certification_image(old_image)

    flash("Certification deleted successfully.", "success")
    return redirect(url_for("admin.certifications"))


@admin_bp.route(
    "/certifications/<int:certification_id>/toggle",
    methods=["POST"]
)
@login_required
def toggle_certification(certification_id):
    certification = db.get_or_404(Certification, certification_id)
    certification.is_visible = not certification.is_visible

    db.session.commit()

    flash("Certification visibility updated.", "success")
    return redirect(url_for("admin.certifications"))


@admin_bp.route("/certification-uploads/<path:filename>")
@login_required
def certification_upload(filename):
    upload_folder = os.path.join(
        current_app.instance_path, "uploads", "certifications"
    )
    return send_from_directory(upload_folder, filename)


# -------------------------
# SKILL MANAGEMENT
# -------------------------

def validate_skill(name, category, display_order, current_skill=None):
    """Validate skill fields and category-specific uniqueness."""

    if not name or not category:
        return "Skill name and category are required."

    if len(name) > 100 or len(category) > 100:
        return "Skill name and category must not exceed 100 characters."

    if display_order < 0:
        return "Display order must be zero or a positive integer."

    duplicate_name_query = Skill.query.filter(
        func.lower(Skill.name) == name.lower(),
        func.lower(Skill.category) == category.lower(),
    )

    duplicate_order_query = Skill.query.filter(
        func.lower(Skill.category) == category.lower(),
        Skill.display_order == display_order,
    )

    if current_skill:
        duplicate_name_query = duplicate_name_query.filter(
            Skill.id != current_skill.id
        )
        duplicate_order_query = duplicate_order_query.filter(
            Skill.id != current_skill.id
        )

    if duplicate_name_query.first():
        return "This skill already exists in the selected category."

    if duplicate_order_query.first():
        return (
            "This display order is already used in this category. "
            "Please choose another number."
        )

    return None


@admin_bp.route("/skills")
@login_required
def skills():
    skill_list = Skill.query.order_by(
        Skill.category.asc(),
        Skill.display_order.asc(),
        Skill.id.asc()
    ).all()

    return render_template(
        "admin/skills.html",
        skills=skill_list,
        total_count=Skill.query.count(),
        active_count=Skill.query.filter_by(is_visible=True).count(),
        inactive_count=Skill.query.filter_by(is_visible=False).count(),
    )


@admin_bp.route("/skills/new", methods=["GET", "POST"])
@login_required
def new_skill():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        category = request.form.get("category", "").strip()

        try:
            raw_order = request.form.get("display_order", "0").strip()

            if not raw_order or not raw_order.isdigit():
                raise ValueError

            display_order = int(raw_order)

        except (ValueError, TypeError):
            flash("Display order must be zero or a positive integer.", "error")
            return render_template("admin/skill_form.html", skill=None)

        error = validate_skill(name, category, display_order)

        if error:
            flash(error, "error")
            return render_template("admin/skill_form.html", skill=None)

        skill = Skill(
            name=name,
            category=category,
            display_order=display_order,
            is_visible=request.form.get("is_visible") == "on",
        )

        db.session.add(skill)
        db.session.commit()

        flash("Skill added successfully.", "success")
        return redirect(url_for("admin.skills"))

    return render_template("admin/skill_form.html", skill=None)


@admin_bp.route("/skills/<int:skill_id>/edit", methods=["GET", "POST"])
@login_required
def edit_skill(skill_id):
    skill = db.get_or_404(Skill, skill_id)

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        category = request.form.get("category", "").strip()

        try:
            raw_order = request.form.get("display_order", "0").strip()

            if not raw_order or not raw_order.isdigit():
                raise ValueError

            display_order = int(raw_order)

        except (ValueError, TypeError):
            flash("Display order must be zero or a positive integer.", "error")
            return render_template("admin/skill_form.html", skill=skill)

        error = validate_skill(
            name,
            category,
            display_order,
            current_skill=skill,
        )

        if error:
            flash(error, "error")
            return render_template("admin/skill_form.html", skill=skill)

        skill.name = name
        skill.category = category
        skill.display_order = display_order
        skill.is_visible = request.form.get("is_visible") == "on"

        db.session.commit()

        flash("Skill updated successfully.", "success")
        return redirect(url_for("admin.skills"))

    return render_template("admin/skill_form.html", skill=skill)


@admin_bp.route("/skills/<int:skill_id>/delete", methods=["POST"])
@login_required
def delete_skill(skill_id):
    skill = db.get_or_404(Skill, skill_id)

    db.session.delete(skill)
    db.session.commit()

    flash("Skill deleted successfully.", "success")
    return redirect(url_for("admin.skills"))


@admin_bp.route("/skills/<int:skill_id>/toggle", methods=["POST"])
@login_required
def toggle_skill(skill_id):
    skill = db.get_or_404(Skill, skill_id)
    skill.is_visible = not skill.is_visible

    db.session.commit()

    flash("Skill visibility updated.", "success")
    return redirect(url_for("admin.skills"))


# -------------------------
# PROFILE MANAGEMENT
# -------------------------

from urllib.parse import urlparse


ALLOWED_CV_EXTENSIONS = {"pdf"}


def save_cv(file):
    if not file or not file.filename:
        return None

    original_name = secure_filename(file.filename)

    if "." not in original_name:
        raise ValueError("Please upload a PDF file for your CV.")

    extension = original_name.rsplit(".", 1)[1].lower()

    if extension not in ALLOWED_CV_EXTENSIONS:
        raise ValueError("Unsupported CV format. Only PDF files are allowed.")

    filename = f"{uuid.uuid4().hex}.pdf"

    upload_folder = os.path.join(
        current_app.instance_path, "uploads", "profile"
    )
    os.makedirs(upload_folder, exist_ok=True)

    file.save(os.path.join(upload_folder, filename))
    return filename


def delete_profile_file(filename):
    if not filename:
        return

    upload_folder = os.path.join(
        current_app.instance_path, "uploads", "profile"
    )
    file_path = os.path.join(upload_folder, filename)

    if os.path.isfile(file_path):
        os.remove(file_path)


def validate_profile(full_name, professional_title, headline,
                     about, linkedin_url, github_url):

    if not full_name or not professional_title:
        return "Full name and professional title are required."

    if len(full_name) > 120:
        return "Full name must not exceed 120 characters."

    if len(professional_title) > 150:
        return "Professional title must not exceed 150 characters."

    if len(headline) > 300:
        return "Headline must not exceed 300 characters."

    if len(linkedin_url) > 255 or len(github_url) > 255:
        return "Social profile URLs must not exceed 255 characters."

    for label, value in (
        ("LinkedIn", linkedin_url),
        ("GitHub", github_url),
    ):
        if value:
            parsed = urlparse(value)
            if parsed.scheme not in {"http", "https"} or not parsed.netloc:
                return f"Please enter a valid {label} URL beginning with http:// or https://."

    return None


@admin_bp.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    profile_record = Profile.query.first()

    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        professional_title = request.form.get(
            "professional_title", ""
        ).strip()
        headline = request.form.get("headline", "").strip()
        about = request.form.get("about", "").strip()
        linkedin_url = request.form.get("linkedin_url", "").strip()
        github_url = request.form.get("github_url", "").strip()

        error = validate_profile(
            full_name,
            professional_title,
            headline,
            about,
            linkedin_url,
            github_url,
        )

        if error:
            flash(error, "error")
            return render_template(
                "admin/profile_form.html",
                profile=profile_record,
            )

        try:
            new_image = save_image(
                request.files.get("profile_image"), "profile"
            )
            new_cv = save_cv(request.files.get("cv_file"))

        except ValueError as error:
            flash(str(error), "error")
            return render_template(
                "admin/profile_form.html",
                profile=profile_record,
            )

        if profile_record is None:
            profile_record = Profile(
                full_name=full_name,
                professional_title=professional_title,
            )
            db.session.add(profile_record)

        old_image = profile_record.profile_image
        old_cv = profile_record.cv_file

        profile_record.full_name = full_name
        profile_record.professional_title = professional_title
        profile_record.headline = headline or None
        profile_record.about = about or None
        profile_record.linkedin_url = linkedin_url or None
        profile_record.github_url = github_url or None

        if new_image:
            profile_record.profile_image = new_image

        if new_cv:
            profile_record.cv_file = new_cv

        try:
            db.session.commit()
        except Exception:
            db.session.rollback()
            delete_profile_file(new_image)
            delete_profile_file(new_cv)
            flash("Unable to save Profile changes. Please try again.", "error")
            return render_template(
                "admin/profile_form.html",
                profile=profile_record,
            )

        if new_image:
            delete_profile_file(old_image)

        if new_cv:
            delete_profile_file(old_cv)

        flash("Profile updated successfully.", "success")
        return redirect(url_for("admin.profile"))

    return render_template(
        "admin/profile_form.html",
        profile=profile_record,
    )


@admin_bp.route("/profile-uploads/<path:filename>")
@login_required
def profile_upload(filename):
    upload_folder = os.path.join(
        current_app.instance_path, "uploads", "profile"
    )
    return send_from_directory(upload_folder, filename)

# -------------------------
# TECH JOURNALS MANAGEMENT
# -------------------------

def validate_journal(title, short_description, external_url):
    if not title or not short_description:
        return "Journal title and short description are required."

    if len(title) > 200:
        return "Journal title must not exceed 200 characters."

    if len(short_description) > 500:
        return "Short description must not exceed 500 characters."

    if external_url:
        parsed = urlparse(external_url)
        if parsed.scheme not in {"http", "https"} or not parsed.netloc:
            return "Please enter a valid external URL beginning with http:// or https://."

    return None


@admin_bp.route("/journals")
@login_required
def journals():
    journal_list = Journal.query.order_by(
        Journal.created_at.desc(),
        Journal.id.desc()
    ).all()

    return render_template(
        "admin/journals.html",
        journals=journal_list,
    )


@admin_bp.route("/journals/new", methods=["GET", "POST"])
@login_required
def new_journal():
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        short_description = request.form.get("short_description", "").strip()
        external_url = request.form.get("external_url", "").strip()
        content = request.form.get("content", "").strip() or None

        error = validate_journal(title, short_description, external_url)
        if error:
            flash(error, "error")
            return render_template("admin/journal_form.html", journal=None)

        journal = Journal(
            title=title,
            short_description=short_description,
            external_url=external_url or None,
            content=content,
        )

        db.session.add(journal)
        db.session.commit()

        flash("Journal added successfully.", "success")
        return redirect(url_for("admin.journals"))

    return render_template("admin/journal_form.html", journal=None)


@admin_bp.route("/journals/<int:journal_id>/edit", methods=["GET", "POST"])
@login_required
def edit_journal(journal_id):
    journal = db.get_or_404(Journal, journal_id)

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        short_description = request.form.get("short_description", "").strip()
        external_url = request.form.get("external_url", "").strip()
        content = request.form.get("content", "").strip() or None

        error = validate_journal(title, short_description, external_url)
        if error:
            flash(error, "error")
            return render_template("admin/journal_form.html", journal=journal)

        journal.title = title
        journal.short_description = short_description
        journal.external_url = external_url or None
        journal.content = content

        db.session.commit()

        flash("Journal updated successfully.", "success")
        return redirect(url_for("admin.journals"))

    return render_template("admin/journal_form.html", journal=journal)


@admin_bp.route("/journals/<int:journal_id>/delete", methods=["POST"])
@login_required
def delete_journal(journal_id):
    journal = db.get_or_404(Journal, journal_id)

    db.session.delete(journal)
    db.session.commit()

    flash("Journal deleted successfully.", "success")
    return redirect(url_for("admin.journals"))

