from django.core.management.base import BaseCommand
from auth_core.models import User, Role
from django.conf import settings
import logging


logger = logging.getLogger("auth_core")


class Command(BaseCommand):
    help = "Create initial superadmin if not exists"

    def handle(self, *args, **kwargs):

        # Создаём роль admin, если нет
        role, _ = Role.objects.get_or_create(
            name="admin", defaults={"description": "Full access to system"}
        )

        email = settings.ADMIN_EMAIL
        password = settings.ADMIN_PASSWORD

        if User.objects.filter(email=email).exists():
            self.stdout.write(self.style.WARNING("Admin already exists"))
            return

        user = User.objects.create_superuser(
            email=email,
            password=password,
            first_name="Super",
            last_name="Admin",
            role=role,
        )
        logger.info("Super Admin user created!")

        self.stdout.write(self.style.SUCCESS("Superadmin created!"))
