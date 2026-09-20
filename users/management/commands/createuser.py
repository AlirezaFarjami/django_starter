"""
Management command to create users for the simplified authentication system.
This replaces the need for user registration endpoints.
"""

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.db import IntegrityError


class Command(BaseCommand):
    help = "Create a new user with username and password"

    def add_arguments(self, parser):
        parser.add_argument("username", type=str, help="Username for the new user")
        parser.add_argument("password", type=str, help="Password for the new user")
        parser.add_argument(
            "--first-name", type=str, default="", help="First name for the user"
        )
        parser.add_argument(
            "--last-name", type=str, default="", help="Last name for the user"
        )
        parser.add_argument(
            "--staff", action="store_true", help="Make the user a staff member"
        )
        parser.add_argument(
            "--superuser", action="store_true", help="Make the user a superuser"
        )

    def handle(self, *args, **options):
        User = get_user_model()
        username = options["username"]
        password = options["password"]
        first_name = options["first_name"]
        last_name = options["last_name"]
        is_staff = options["staff"]
        is_superuser = options["superuser"]

        try:
            user = User(
                username=username,
                first_name=first_name,
                last_name=last_name,
                is_staff=is_staff,
                is_superuser=is_superuser,
            )
            user.set_password(password)
            user.save()

            self.stdout.write(
                self.style.SUCCESS(f'Successfully created user "{username}"')
            )

            if is_superuser:
                self.stdout.write(self.style.WARNING("User has superuser privileges"))
            elif is_staff:
                self.stdout.write(self.style.WARNING("User has staff privileges"))

        except IntegrityError as e:
            raise CommandError(f'User "{username}" already exists') from e
        except Exception as e:
            raise CommandError(f"Error creating user: {str(e)}") from e
