from django.db import migrations


def create_initial_data(apps, schema_editor):
    Role = apps.get_model("auth_core", "Role")
    BusinessElement = apps.get_model("auth_core", "BusinessElement")
    AccessRule = apps.get_model("auth_core", "AccessRule")

    roles = {
        "admin": "Администратор системы",
        "manager": "Менеджер",
        "user": "Обычный пользователь",
    }

    for name, desc in roles.items():
        Role.objects.get_or_create(name=name, defaults={"description": desc})

    products_element, _ = BusinessElement.objects.get_or_create(
        code="products",
        defaults={
            "name": "Products",
            "description": "Product objects for mock/test",
        },
    )

    user_role = Role.objects.get(name="user")

    AccessRule.objects.get_or_create(
        role=user_role,
        element=products_element,
        defaults={
            "create_permission": True,
            "read_permission": True,
            "read_all_permission": False,
            "update_permission": True,
            "update_all_permission": False,
            "delete_permission": True,
            "delete_all_permission": False,
        },
    )


class Migration(migrations.Migration):

    dependencies = [
        ("auth_core", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(create_initial_data),
    ]
    