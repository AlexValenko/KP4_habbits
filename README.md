# Трекер полезных привычек

Backend-приложение на Django REST Framework для управления привычками и отправки напоминаний в Telegram.

## Возможности

- Регистрация и авторизация пользователей через JWT.
- Создание, просмотр, редактирование и удаление привычек.
- Просмотр публичных привычек.
- Настройка времени и периодичности напоминаний от 1 до 7 дней.
- Отправка уведомлений через Telegram.
- Автоматическое тестирование и деплой на виртуальную машину Yandex Cloud.

## Технологии

- Python 3.14
- Django и Django REST Framework
- PostgreSQL
- Redis
- Celery и Celery Beat
- Gunicorn
- Nginx
- Docker и Docker Compose
- Poetry
- GitHub Actions

## Архитектура

| Сервис | Назначение |
|---|---|
| `web` | Django и Gunicorn |
| `db` | Хранение данных PostgreSQL |
| `redis` | Кеш Django и брокер сообщений Celery |
| `worker` | Выполнение задач Celery |
| `beat` | Планирование периодических задач |
| `nginx` | Приём HTTP-запросов и выдача статических файлов |

## Установка проекта

```cmd
git clone https://github.com/AlexValenko/KP4_habbits.git
cd KP4_habbits
```

## Настройка переменных окружения

В проекте предусмотрены два способа запуска.

| Способ запуска | Шаблон | Рабочий файл |
|---|---|---|
| Docker Compose | `.env.example` | `.env` в корне проекта |
| Python и Poetry | `config/.env.template` | `config/.env` |

Выберите способ запуска и создайте соответствующий файл.

### Docker Compose

В CMD из корня проекта выполните

```cmd
copy .env.example .env
```

Заполните `.env`.

Пример локальных настроек

```env
SECRET_KEY=local-development-key
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

NAME=habits_db
DB_USER=habits_user
PASSWORD=local_habits_password
HOST=db
PORT=5432

REDIS_CACHE_URL=redis://redis:6379/1
CELERY_BROKER_URL=redis://redis:6379/0
CELERY_RESULT_BACKEND=redis://redis:6379/2

TG_TOKEN=
```

В Docker Compose сервисы обращаются друг к другу по именам `db` и `redis`.

Docker Compose использует корневой `.env` для подстановки переменных в `compose.yaml`. Через `env_file` переменные также передаются контейнерам приложения.

Для отправки уведомлений укажите токен Telegram-бота в `TG_TOKEN`.

### Запуск без Docker

В CMD из корня проекта выполните

```cmd
copy config\.env.template config\.env
```

Заполните `config/.env` адресами локальных PostgreSQL и Redis.

Пример настроек подключения

```env
NAME=habits_db
DB_USER=habits_user
PASSWORD=local_habits_password
HOST=127.0.0.1
PORT=5432

REDIS_CACHE_URL=redis://127.0.0.1:6379/1
CELERY_BROKER_URL=redis://127.0.0.1:6379/0
CELERY_RESULT_BACKEND=redis://127.0.0.1:6379/2
```

Для этого способа запуска PostgreSQL и Redis должны быть доступны на компьютере.

### Общие настройки

В обоих вариантах задайте `SECRET_KEY` и параметры подключения к PostgreSQL.

Для отправки уведомлений укажите `TG_TOKEN`.

Шаблоны `.env.example` и `config/.env.template` хранятся в репозитории.

## Локальный запуск через Docker Compose

### 1. Собрать образ приложения

```cmd
docker compose build web
```

### 2. Запустить PostgreSQL и Redis

```cmd
docker compose up -d db redis
```

Проверить готовность PostgreSQL

```cmd
docker compose exec db pg_isready -U habits_user -d habits_db
```

Дождитесь сообщения `accepting connections`.

### 3. Выполнить миграции

```cmd
docker compose run --rm --no-deps web python manage.py migrate
```

### 4. Собрать статические файлы

```cmd
docker compose run --rm --no-deps web python manage.py collectstatic --noinput
```

### 5. Запустить все сервисы

```cmd
docker compose up -d
```

Проверить состояние контейнеров

```cmd
docker compose ps
```

### 6. Открыть документацию API

- Swagger UI — http://127.0.0.1:8080/swagger/
- ReDoc — http://127.0.0.1:8080/redoc/

### Остановка приложения

```cmd
docker compose down
```

Данные PostgreSQL сохраняются в Docker Volume.

## Локальный запуск без Docker

### 1. Установить зависимости

```cmd
poetry install --no-root
```

### 2. Подготовить окружение

Создайте `config/.env` по инструкции выше.

Запустите локальные PostgreSQL и Redis.

### 3. Выполнить миграции

```cmd
poetry run python manage.py migrate
```

### 4. Запустить Django

```cmd
poetry run python manage.py runserver
```

Swagger будет доступен по адресу

http://127.0.0.1:8000/swagger/

### 5. Запустить Celery

В отдельном терминале запустите Worker.

```cmd
poetry run celery -A config worker -l INFO -P eventlet
```

В следующем терминале запустите Beat.

```cmd
poetry run celery -A config beat -l INFO
```

## Работа с API

### Регистрация и авторизация

1. Зарегистрировать пользователя через `POST /users/register/`.
2. Получить JWT через `POST /users/login/`.
3. Передавать access token в заголовке `Authorization`.

```text
Authorization: Bearer <access_token>
```

Для обновления access token используется `POST /users/token/refresh/`.

### Подключение Telegram

1. Указать токен бота в `TG_TOKEN`.
2. Получить свой `telegram_chat_id`.
3. Обновить профиль через `PATCH /users/me/update/`.

### Создание привычки

Отправить запрос `POST /habits/create/`.

Пример тела запроса

```json
{
  "action": "Выпить стакан воды",
  "place": "Дома",
  "time": "09:00",
  "interval_days": 1,
  "time_seconds": 30,
  "prize": "",
  "is_public": false
}
```

Время напоминаний используется по часовому поясу `Europe/Moscow`.

## Периодические задачи

Celery Beat каждые 60 секунд запускает `sync_habit_schedules`.

Задача создаёт и обновляет расписания привычек в PostgreSQL.

В назначенное время Beat передаёт задачу `send_habit_reminder` через Redis в Celery Worker.

Worker проверяет периодичность привычки и отправляет сообщение в Telegram в подходящий день.

Просмотр логов

```cmd
docker compose logs -f worker beat
```

`Ctrl+C` завершает просмотр логов. Контейнеры продолжают работать.

## Тестирование и линтинг

Запуск тестов Django

```cmd
docker compose exec web python manage.py test
```

Проверка Flake8

```cmd
docker compose exec web flake8 config habits users manage.py
```

Проверка Black

```cmd
docker compose exec web black --check config habits users manage.py
```

Проверка isort

```cmd
docker compose exec web isort --check-only config habits users manage.py
```

## CI/CD

GitHub Actions настроен в `.github/workflows/ci.yaml`.

При отправке коммита выполняются

1. Сборка Docker-образа.
2. Запуск PostgreSQL и Redis.
3. Тесты Django.
4. Проверки Flake8, Black и isort.

При успешных проверках ветки `feature/task2-deploy` запускается автоматический деплой на VM.

Pull Request в `develop` запускает проверки без деплоя.

## Деплой на Yandex Cloud

### Требования к серверу

- Виртуальная машина с Ubuntu.
- Docker и Docker Compose.
- SSH-доступ.
- Доступный порт 80 для HTTP.
- Пользователь с правом запуска Docker.

### Настройка сервера

Создать каталог проекта

```bash
mkdir -p ~/habits-deploy
```

В каталоге разместить серверный `.env`.

Основные отличия серверных настроек

```env
DEBUG=False
ALLOWED_HOSTS=ВНЕШНИЙ_IP_VM
NGINX_BIND=0.0.0.0
NGINX_PORT=80
```

Также необходимо задать `SECRET_KEY`, `PASSWORD` и остальные переменные подключения к сервисам.

Для сервера используйте отдельные секретные значения.

### Настройка GitHub Actions

Создать Repository Secrets в разделе Settings → Secrets and variables → Actions.

| Secret | Назначение |
|---|---|
| `SSH_HOST` | Внешний IP виртуальной машины |
| `SSH_USER` | Пользователь SSH |
| `SSH_PRIVATE_KEY` | Приватный ключ для подключения |
| `SSH_KNOWN_HOSTS` | Запись публичного ключа сервера |

Приватный SSH-ключ и серверный `.env` должны оставаться вне репозитория.

### Серверная конфигурация Docker

Для сервера используются два файла

- `compose.yaml` — общая конфигурация.
- `compose.prod.yaml` — проверки готовности сервисов и политика перезапуска контейнеров.

GitHub Actions передаёт файлы проекта на VM, собирает Docker-образ, выполняет миграции, собирает статику и запускает сервисы.

Серверный `.env` хранится в `/home/alex/habits-deploy/.env`.

### Проверка состояния приложения

В SSH-терминале Ubuntu выполнить

```bash
docker ps --filter label=com.docker.compose.project=habits-prod
```

Документация доступна по адресу

```text
http://ВНЕШНИЙ_IP_VM/swagger/
```

Для публичной эксплуатации с реальными учётными данными необходимо настроить HTTPS.