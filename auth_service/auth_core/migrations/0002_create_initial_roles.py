from django.db import migrations


def create_initial_roles(apps, schema_editor):
    Role = apps.get_model("your_app", "Role")
    Role.objects.create(name="admin", description="Администратор системы")
    Role.objects.create(name="manager", description="Менеджер")
    Role.objects.create(name="user", description="Обычный пользователь")


class Migration(migrations.Migration):
    dependencies = [
        ("your_app", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(create_initial_roles),
    ]
