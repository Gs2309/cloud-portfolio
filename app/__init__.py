
import os

from flask import Flask

from app.commands import register_commands
from config import configurations
from app.extensions import db, migrate, csrf, login_manager


def create_app(config_name=None):

    app = Flask(__name__, instance_relative_config=True)

    # Select environment configuration
    config_name = config_name or os.environ.get(
        "APP_ENV", "development"
    )

    app.config.from_object(configurations[config_name])

    # Ensure instance directory exists
    os.makedirs(app.instance_path, exist_ok=True)

    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)
    csrf.init_app(app)

    login_manager.init_app(app)
    login_manager.login_view = "auth.login"
    login_manager.login_message = "Please log in to access this page."

    # Import database models
    from app.models import AdminUser

    # Load logged-in administrator
    @login_manager.user_loader
    def load_user(user_id):
        try:
            return db.session.get(AdminUser, int(user_id))
        except (ValueError, TypeError):
            return None

    # Register public routes
    from app.public.routes import public_bp
    app.register_blueprint(public_bp)

    from app.auth.routes import auth_bp
    app.register_blueprint(auth_bp)

    from app.admin.routes import admin_bp
    app.register_blueprint(admin_bp)

    from app.commands import register_commands
    register_commands(app)

    return app
