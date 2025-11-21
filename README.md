# Сервис аутентификации и авторизации

## Описание. Архитектура и схема работы

**Основные функции:**
- **Аутентификация пользователей**: Проверка email и пароля, хранение, создание и удаление пользовательских сессий.
- **Управление токенами**: Генерации токенов пользовательской сессии.
- **API-ориентированность**: RESTful API для интеграции с фронтендом или другими микросервисами.
- **Логирование**: Детализированное логирование для отладки и мониторинга.

**Роль в системе:**
- Обеспечение безопасной аутентификации.
- Хранение данных о пользователях в БД.
- Интеграция с другими сервисами через API для передачи пользовательских данных и токенов.

Процесс выглядит так:

1. Клиент выполняет логин → Auth Service создаёт сессию и возвращает токен.
2. Любой запрос проходит через **AuthMiddleware**, который:
   - извлекает токен из Cookie или header
   - валидирует токен в модели Session
   - устанавливает `request.user` и `request.session_instance`
3. Permissions определяют:
   - роль пользователя
   - объект доступа (BusinessElement)
   - разрешение (create/read/update/delete)
   - является ли пользователь владельцем объекта
4. Если прав нет → 403 Forbidden.

---

## Основные модели

### **User**
Пользователь + роль + soft delete + сессии.

### **Role**
Тип пользователя: admin / manager / user.

### **BusinessElement**
Описание сущности, к которой проверяются права (например, `products`).

### **AccessRule**
Матрица разрешений вида:

- create_permission  
- read_permission  
- read_all_permission  
- update_permission  
- update_all_permission  
- delete_permission  
- delete_all_permission  

### **Session**
Хэш токена, срок действия, активность.


## Технологии и зависимости

### Технологический стек
- **Python**: 3.13
- **Django**: 5.2.4
- **Django REST Framework**: Для создания RESTful API.
- **PostgreSQL**: Для хранения данных.

### Ключевые зависимости
- `django`: Фреймворк для веб-разработки.
- `djangorestframework`: Инструменты для создания RESTful API.
- Полный список зависимостей указан в `pyproject.toml`.

## Начало работы

### Требования
- Python >= 3.13
- uv (для управления зависимостями)
- PostgreSQL

### Установка

1. **Клонирование репозитория**:
   ```bash
   git clone 
   cd auth_service_em
   ```

2. **Установка зависимостей**:
   ```bash
   uv sync
   ```

3. **Настройка окружения**:
   - Скопируйте файл примера окружения:
     ```bash
     cp .env.example .env
     ```
   - Обновите `.env` с настройками базы данных и других параметров.

4. **Запуск миграций базы данных**:
   ```bash
   uv run python manage.py migrate
   ```

5. **Запуск локального сервера**:
   ```bash
   uv run python manage.py runserver
   ```
   Сервис будет доступен по адресу: [http://localhost:8000](http://localhost:8000).

## Запуск через Docker

### Требования
- Docker
- Docker Compose

**Запуск локального сервера**:
   Создать и запустить все требуемые контейнеры:
   ```bash
   docker-compose up -d --build
   ```
   После этого сервис станет доступен на порту, указанном в `docker-compose.yml`.

   Для остановки сервиса:
   ```bash
   docker-compose stop
   ```

   Для повторного запуска:
   ```bash
   docker-compose start
   ```

   Для остановки и удаления всех созданных контейнеров:
   ```bash
   docker-compose down
   ```

# 📡 Полные Эндпоинты API

Префикс: `api/v1/`

---

# 🔐 AUTH

## **POST /auth/register/**
Регистрация пользователя.

Тело запроса:
```json
{
  "email": "user@mail.com",
  "password": "123456",
  "first_name": "Иван",
  "last_name": "Иванов"
}
```

---

## **POST /auth/login/**
Авторизация + выдача токена.

Тело запроса:
```json
{
  "email": "user@mail.com",
  "password": "123456"
}
```
---

## **POST /auth/logout/**
Деактивация текущей сессии.

---

## **GET /auth/profile/**
Получить данные текущего пользователя.

---

## **PATCH /auth/profile/**
Обновить профиль.

---

## **DELETE /auth/profile/**
Мягкое удаление (soft delete).

---

# 👥 Roles (роли)

## **GET /access/roles/**
Список ролей.

## **POST /access/roles/**
Создание роли.

## **GET /access/roles/{id}/**
Информация о роли.

## **PATCH /access/roles/{id}/**
Обновить роль.

## **DELETE /access/roles/{id}/**
Удалить роль.

---

# 🏷 Business Elements

## **GET /access/elements/**
Список элементов.

## **POST /access/elements/**
Создать бизнес-объект.

## **GET /access/elements/{id}/**
Информация.

## **PATCH /access/elements/{id}/**
Обновление.

## **DELETE /access/elements/{id}/**
Удаление.

---

# 🔐 Access Rules (RBAC)

## **GET /access/rules/**
Список всех правил.

## **POST /access/rules/**
Создать правило.

Пример:
```json
{
  "role": 3,
  "element": 1,
  "read_permission": true,
  "create_permission": true,
  "update_permission": true,
  "delete_permission": true
}
```

## **GET /access/rules/{id}/**
Детальная информация.

## **PATCH /access/rules/{id}/**
Обновление.

## **DELETE /access/rules/{id}/**
Удаление.

---

# 📦 Products (реальный объект с проверкой прав)

Используются реальные таблицы PostgreSQL.

## **GET /products/**
Если есть `read_all_permission` → возвращает все  
Иначе → только свои.

---

## **POST /products/**
Создать продукт (нужно `create_permission`).

Тело:
```json
{
  "name": "Телефон"
}
```

---

## **GET /products/{id}/**
Получить продукт:
- если владелец → `read_permission`
- если не владелец → `read_all_permission`

---

## **PATCH /products/{id}/**
Обновить:
- свои → `update_permission`
- чужие → `update_all_permission`

---

## **DELETE /products/{id}/**
Удалить:
- свои → `delete_permission`
- чужие → `delete_all_permission`

---