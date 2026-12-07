
import click

from app.extensions import db
from app.models import AdminUser


def register_commands(app):

    @app.cli.command("create-admin")
    def create_admin():

        # Allow only one administrator
        if AdminUser.query.first():
            click.echo("An administrator account already exists.")
            return

        username = click.prompt("Enter admin username")

        password = click.prompt(
            "Enter admin password",
            hide_input=True,
            confirmation_prompt=True
        )

        if len(password) < 12:
            click.echo("Password must be at least 12 characters long.")
            return

        admin = AdminUser(username=username)
        admin.set_password(password)

        db.session.add(admin)
        db.session.commit()

        click.echo("Administrator account created successfully.")
