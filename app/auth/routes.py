
from flask import render_template, redirect, url_for, flash
from flask import request
from flask_login import login_user, logout_user, current_user, login_required

from app.auth import auth_bp
from app.models import AdminUser


@auth_bp.route("/login", methods=["GET", "POST"])
def login():

    if current_user.is_authenticated:
        return redirect(url_for("admin.dashboard"))

    if request.method == "POST":

        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        user = AdminUser.query.filter_by(username=username).first()

        if user and user.check_password(password):
            login_user(user)
            next_page = request.args.get("next")

            if not next_page or not next_page.startswith("/"):
                next_page = url_for("admin.dashboard")

            return redirect(next_page)

        flash("Invalid username or password.", "error")

    return render_template("auth/login.html")


@auth_bp.route("/logout")
@login_required
def logout():

    logout_user()
    flash("You have been logged out.", "success")

    return redirect(url_for("auth.login"))
