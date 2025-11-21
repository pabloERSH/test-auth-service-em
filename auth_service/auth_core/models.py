from django.db import models
from django.contrib.auth.models import (
    AbstractBaseUser,
    BaseUserManager,
    PermissionsMixin,
)
from django.utils import timezone
from django.conf import settings
import bcrypt
import secrets
import hashlib
from typing import Tuple
import logging


logger = logging.getLogger("auth_core")


class Role(models.Model):
    name = models.CharField(max_length=50, unique=True, verbose_name="Название роли")
    description = models.TextField(blank=True, verbose_name="Описание роли")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Создана")

    class Meta:
        verbose_name = "Роль"
        verbose_name_plural = "Роли"
        db_table = "roles"

    def __str__(self) -> str:
        return self.name


class UserManager(BaseUserManager):
    def create_user(self, email: str, password: str = None, **extra_fields) -> "User":
        if not email:
            raise ValueError("Email обязателен для создания пользователя.")

        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)

        if password:
            user.set_password(password)

        user.save(using=self._db)
        return user

    def create_superuser(
        self, email: str, password: str = None, **extra_fields
    ) -> "User":
        extra_fields.setdefault("is_active", True)
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)

        role = Role.objects.filter(name="admin").first()
        if role:
            extra_fields["role"] = role

        return self.create_user(email, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    email = models.EmailField(unique=True, verbose_name="Email")
    first_name = models.CharField(max_length=50, verbose_name="Имя")
    last_name = models.CharField(max_length=50, verbose_name="Фамилия")
    patronymic = models.CharField(max_length=50, blank=True, verbose_name="Отчество")

    role = models.ForeignKey(
        "Role", on_delete=models.SET_NULL, null=True, verbose_name="Роль"
    )

    is_active = models.BooleanField(default=True, verbose_name="Активен")
    is_staff = models.BooleanField(default=False, verbose_name="Персонал")

    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Создан")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Обновлен")
    deleted_at = models.DateTimeField(null=True, blank=True, verbose_name="Удален")

    objects = UserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["first_name", "last_name"]

    class Meta:
        verbose_name = "Пользователь"
        verbose_name_plural = "Пользователи"
        db_table = "users"

    def __str__(self) -> str:
        return f"{self.email} ({self.first_name} {self.last_name})"

    def set_password(self, raw_password: str) -> None:
        """Хеширование пароля"""
        salt = bcrypt.gensalt()
        self.password = bcrypt.hashpw(raw_password.encode("utf-8"), salt).decode(
            "utf-8"
        )

    def check_password(self, raw_password: str) -> bool:
        """Проверка пароля"""
        return bcrypt.checkpw(
            raw_password.encode("utf-8"), self.password.encode("utf-8")
        )

    def soft_delete(self) -> None:
        """Мягкое удаление пользователя"""
        self.is_active = False
        self.deleted_at = timezone.now()
        self.save()

    def get_full_name(self) -> str:
        """Полное имя пользователя"""
        return f"{self.last_name} {self.first_name} {self.patronymic}".strip()


class BusinessElement(models.Model):
    name = models.CharField(
        max_length=100, unique=True, verbose_name="Название объекта"
    )
    description = models.TextField(blank=True, verbose_name="Описание объекта")
    code = models.SlugField(max_length=50, unique=True, verbose_name="Код объекта")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Создан")

    class Meta:
        verbose_name = "Бизнес-объект"
        verbose_name_plural = "Бизнес-объекты"
        db_table = "business_elements"

    def __str__(self) -> str:
        return f"{self.name} ({self.code})"


class AccessRule(models.Model):
    role = models.ForeignKey(
        Role, on_delete=models.CASCADE, verbose_name="Роль", related_name="access_rules"
    )
    element = models.ForeignKey(
        BusinessElement,
        on_delete=models.CASCADE,
        verbose_name="Бизнес-объект",
        related_name="access_rules",
    )

    create_permission = models.BooleanField(default=False, verbose_name="Создание")
    read_permission = models.BooleanField(default=False, verbose_name="Чтение своих")
    read_all_permission = models.BooleanField(default=False, verbose_name="Чтение всех")
    update_permission = models.BooleanField(
        default=False, verbose_name="Обновление своих"
    )
    update_all_permission = models.BooleanField(
        default=False, verbose_name="Обновление всех"
    )
    delete_permission = models.BooleanField(
        default=False, verbose_name="Удаление своих"
    )
    delete_all_permission = models.BooleanField(
        default=False, verbose_name="Удаление всех"
    )

    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Создано")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Обновлено")

    class Meta:
        verbose_name = "Правило доступа"
        verbose_name_plural = "Правила доступа"
        db_table = "access_rules"
        unique_together = ["role", "element"]

    def __str__(self) -> str:
        return f"Acces rule: {self.role.name} -> {self.element.name}"

    def has_permission(self, permission_type: str, is_owner: bool) -> bool:
        """Проверка конкретного права доступа"""
        permission_map = {
            "read": "read_all_permission" if not is_owner else "read_permission",
            "create": "create_permission",
            "update": "update_all_permission" if not is_owner else "update_permission",
            "delete": "delete_all_permission" if not is_owner else "delete_permission",
        }
        if permission_type in permission_map:
            return getattr(self, permission_map[permission_type])
        else:
            raise ValueError("Запрошен некорректный тип доступа.")


class SessionManager(models.Manager):
    def generate_token(self) -> str:
        """Генерация безопасного токена"""
        return secrets.token_urlsafe(64)

    def hash_token(self, token: str) -> str:
        """Хеширование токена с солью"""
        salt = f"session_salt_{settings.SECRET_KEY}"
        return hashlib.pbkdf2_hmac(
            "sha256", token.encode("utf-8"), salt.encode("utf-8"), 100000
        ).hex()

    def create_session(self, user: User) -> Tuple[str, "Session"]:
        """Создание новой сессии"""
        raw_token = self.generate_token()
        token_hash = self.hash_token(raw_token)

        session = self.model(
            user=user,
            token_hash=token_hash,
            expires_at=timezone.now()
            + timezone.timedelta(days=int(settings.ACTIVE_DAYS)),
        )
        session.save()

        logger.info(
            f"Session created user email={session.user.email} expires_at={session.expires_at}"
        )
        return raw_token, session

    def validate_token(self, token: str):
        """Валидация токена"""
        if not token:
            return None

        token_hash = self.hash_token(token)

        return (
            self.filter(
                token_hash=token_hash, is_active=True, expires_at__gt=timezone.now()
            )
            .select_related("user", "user__role")
            .first()
        )


class Session(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        verbose_name="Пользователь",
        related_name="sessions",
    )
    token_hash = models.CharField(
        max_length=128, unique=True, verbose_name="Хеш токена"
    )
    expires_at = models.DateTimeField(verbose_name="Истекает")
    is_active = models.BooleanField(default=True, verbose_name="Активна")

    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Создана")

    objects = SessionManager()

    class Meta:
        verbose_name = "Сессия"
        verbose_name_plural = "Сессии"
        db_table = "sessions"
        indexes = [
            models.Index(fields=["token_hash"]),
            models.Index(fields=["expires_at"]),
            models.Index(fields=["is_active"]),
        ]

    def __str__(self) -> str:
        return f"Сессия {self.user.email} ({self.created_at})"

    def deactivate(self) -> None:
        """Деактивация сессии"""
        self.is_active = False
        self.save(update_fields=["is_active"])

    def is_expired(self) -> bool:
        """Проверка истечения срока действия"""
        return timezone.now() > self.expires_at

    def extend(self, days: int = settings.ACTIVE_DAYS) -> None:
        """Продление сессии"""
        self.expires_at = timezone.now() + timezone.timedelta(days=days)
        self.save(update_fields=["expires_at"])


class Product(models.Model):
    name = models.CharField(max_length=200)
    owner = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="products"
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "products"

    def __str__(self):
        return f"{self.name} (id={self.id})"
    