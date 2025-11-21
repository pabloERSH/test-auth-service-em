from rest_framework import serializers
from .models import User, Role, BusinessElement, AccessRule
from .models import Product
import logging


logger = logging.getLogger("auth_core")


class UserRegistrationSerializer(serializers.Serializer):
    email = serializers.EmailField(label="Email", required=True)
    password = serializers.CharField(
        write_only=True, min_length=6, style={"input_type": "password"}, label="Пароль"
    )
    password_confirm = serializers.CharField(
        write_only=True,
        min_length=6,
        style={"input_type": "password"},
        label="Подтверждение пароля",
    )
    first_name = serializers.CharField(label="Имя", required=True)
    last_name = serializers.CharField(label="Фамилия", required=True)
    patronymic = serializers.CharField(
        label="Отчество", required=False, allow_blank=True
    )

    class Meta:
        model = User
        fields = [
            "email",
            "first_name",
            "last_name",
            "patronymic",
            "password",
            "password_confirm",
        ]
        extra_kwargs = {
            "email": {"label": "Email"},
            "first_name": {"label": "Имя"},
            "last_name": {"label": "Фамилия"},
            "patronymic": {"label": "Отчество"},
        }

    def validate(self, attrs):
        if attrs["password"] != attrs["password_confirm"]:
            raise serializers.ValidationError(
                {"password_confirm": "Пароли не совпадают."}
            )

        if User.objects.filter(email=attrs["email"]).exists():
            raise serializers.ValidationError(
                {"email": "Пользователь с таким email уже существует."}
            )

        return attrs

    def create(self, validated_data):
        validated_data.pop("password_confirm")

        user = User.objects.create_user(**validated_data)

        try:
            user_role = Role.objects.get(name="user")
            user.role = user_role
            user.save()
        except Role.DoesNotExist:
            pass

        return user


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        email = attrs["email"]
        password = attrs["password"]

        user = User.objects.filter(email=email, is_active=True).first()
        if not user:
            logger.warning(f"Login failed: user not found email={email}")
            raise serializers.ValidationError("Неверный email или пароль.")

        if not user.check_password(password):
            logger.warning(f"Login failed: wrong password email={email}")
            raise serializers.ValidationError("Неверный email или пароль.")

        attrs["user"] = user
        return attrs


class UserSerializer(serializers.ModelSerializer):
    role = serializers.StringRelatedField()

    class Meta:
        model = User
        fields = [
            "id",
            "email",
            "first_name",
            "last_name",
            "patronymic",
            "role",
            "is_active",
            "created_at",
            "updated_at",
        ]


class UserUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["first_name", "last_name", "patronymic", "email"]

    def validate_email(self, email):
        user = self.instance
        if User.objects.exclude(id=user.id).filter(email=email).exists():
            raise serializers.ValidationError("Этот email уже используется.")
        return email


class SoftDeleteSerializer(serializers.Serializer):
    confirm = serializers.BooleanField()

    def validate_confirm(self, value):
        if not value:
            raise serializers.ValidationError("Требуется подтверждение удаления.")
        return value


class RoleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Role
        fields = ["id", "name", "description"]


class BusinessElementSerializer(serializers.ModelSerializer):
    class Meta:
        model = BusinessElement
        fields = ["id", "name", "description", "code"]


class AccessRuleSerializer(serializers.ModelSerializer):
    role = serializers.SlugRelatedField(slug_field="name", queryset=Role.objects.all())
    element = serializers.SlugRelatedField(
        slug_field="code", queryset=BusinessElement.objects.all()
    )

    class Meta:
        model = AccessRule
        fields = [
            "id",
            "role",
            "element",
            "create_permission",
            "read_permission",
            "read_all_permission",
            "update_permission",
            "update_all_permission",
            "delete_permission",
            "delete_all_permission",
        ]


class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = ["id", "name", "owner", "created_at"]
        read_only_fields = ["id", "owner", "created_at"]
