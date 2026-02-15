# Authentication Microservice

Микросервис аутентификации и авторизации с ролевой моделью доступа.  
Хранение данных: PostgreSQL (основная БД), Redis (для токенов).

## Эндпоинты API

### Аутентификация
| Метод | Эндпоинт            | Описание                          | Доступ               |
|-------|---------------------|-----------------------------------|----------------------|
| POST  | `/auth/register`    | Регистрация нового пользователя   | public               |
| POST  | `/auth/login`       | Вход, получение токенов           | public               |
| POST  | `/user/logout/user` | Выход                             | authenticated        |
| POST  | `/auth/refresh`     | Обновление access токена          | public (с refresh)   |

### Пользователи (самостоятельное управление)
| Метод | Эндпоинт                    | Описание                          | Права                |
|-------|-----------------------------|-----------------------------------|----------------------|
| GET   | `/user/me`                  | Получить данные пользователя      | authenticated        |
| PUT   | `/user/update/user`         | Обновить свой профиль             | authenticated        |
| DELETE| `/user/delete/user`         | Мягкое удаление аккаунта          | authenticated        |
| PUT   | `/user/update_password/user`| Обновить пароль                   | authenticated        |
| PUT   | `/user/update_email/user`   | Обновить email                    | authenticated        |

### Администрирование (только для пользователей с ролью `admin`)
| Метод | Эндпоинт                                       | Описание                            |
|-------|------------------------------------------------|-------------------------------------|
| GET   | `/admin/users`                                 | Получить список всех пользователей  |
| GET   | `/admin/users/{user_id}`                       | Получить данные пользователя        |
| PUT   | `/admin/users/update/{user_id}`                | Обновить данные пользователя        |
| DELETE| `/admin/users/delete/{user_id}`                | Мягкое удаление пользователя        |
| GET   | `/admin/roles`                                 | Получить список всех ролей          |
| POST  | `/admin/roles/create_role`                     | Создать новую роль                  |
| PUT   | `/admin/roles/update/{role_id}`                | Обновить роль                       |
| DELETE| `/admin/roles/delete/{role_id}`                | Удалить роль                        |
| GET   | `/admin/permissions`                           | Получить список всех разрешений     |
| POST  | `/admin/permissions/create_permission`         | Создать новое разрешение            |
| DELETE| `/admin/permissions/delete/{permission_id}`    | Удалить разрешение                  |
| POST  | `/admin/roles/permissions`                     | Назначить разрешение роли           |
| DELETE| `/admin/roles/permissions/delete`              | Убрать разрешение у роли            |
| POST  | `/admin/users/roles`                           | Назначить роль пользователю         |
| DELETE| `/admin/users/roles/delete`                    | Убрать роль у пользователя          |


## Установка и запуск

### Предварительные требования
- Установленные [Docker](https://docs.docker.com/get-docker/) и [Docker Compose](https://docs.docker.com/compose/install/)
- [Poetry](https://python-poetry.org/docs/#installation) (для локальной разработки)

### Переменные окружения
Создайте файл `.env` в корне проекта (пример в `.env.example`):

### Запуск
1. Клонируйте репозиторий:
git clone https://github.com/B1zn3/Authentication-Microservice.git
2. Установите зависимости через Poetry:
poetry install
3. Активируйте виртуальное окружение:
poetry shell
4. Запустите контейнеры (PostgreSQL и Redis):
docker-compose up -d
5. Примените миграции базы данных:
poetry run alembic upgrade head
6. Запустите сервер:
poetry run uvicorn src.main:app --host localhost --port 8000 --reload

Сервис будет доступен по адресу: http://localhost:8000
Документация API (Swagger): http://localhost:8000/docs
