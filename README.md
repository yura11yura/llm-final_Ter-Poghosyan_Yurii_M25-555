Выполнил: Тер-Погосян Юрий М25-555

# Двухсервисная система LLM-консультаций

Распределённая система, состоящая из двух логически и технически независимых сервисов, каждый из которых выполняет строго определённую роль. Архитектура построена по принципу разделения ответственности: один сервис отвечает исключительно за аутентификацию и выпуск токенов, второй — за предоставление функциональности LLM-консультаций через Telegram-бота. Такое разделение позволяет изолировать чувствительную логику работы с пользователями и учетными данными от прикладного сервиса, работающего с внешними пользователями и внешними API.

## Архитектура

- **Auth Service** – регистрация, логин, выдача JWT, хранение пользователей в SQLite.
- **Bot Service** – Telegram бот, проверка JWT, публикация задач в RabbitMQ.
- **Celery Worker** – асинхронный вызов OpenRouter, отправка ответа пользователю.
- **RabbitMQ** – брокер очередей.
- **Redis** – хранение JWT (привязка к Telegram user_id) и бэкенд результатов Celery.

## Установка и запуск проекта

### Требования

- Docker и Docker Compose
- Python 3.11+
- Telegram Bot Token (получить у @BotFather)
- OpenRouter API Key (получить на openrouter.ai)

### Настройка переменных окружения

1. Создайте `.env` в папке `auth_service/`, шаблон:

```
APP_NAME=auth-service
ENV=local

JWT_SECRET=change_me_super_secret
JWT_ALG=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60

SQLITE_PATH=./auth.db 
```

2. Создайте `.env` в папке `auth_service/`, заполните `TELEGRAM_BOT_TOKEN` и `OPENROUTER_API_KEY`, шаблон:

```
APP_NAME=bot-service
ENV=local

TELEGRAM_BOT_TOKEN="your_tg_token_here"

JWT_SECRET=change_me_super_secret
JWT_ALG=HS256

REDIS_URL=redis://redis:6379/0
RABBITMQ_URL=amqp://guest:guest@rabbitmq:5672//

OPENROUTER_API_KEY="your_token_here"
OPENROUTER_BASE_URL=https://openrouter.ai/api/v1
OPENROUTER_MODEL=openrouter/free
OPENROUTER_SITE_URL=https://example.com
OPENROUTER_APP_NAME=bot-service
```

В корневой папке проекта выполните:

`docker-compose up --build`

## Пользовательский сценарий

1. Регистрация в Auth Service: Отправьте `POST запрос на /auth/register` с `email` формата `surname@email.com` и паролем.

2. Получение JWT токена: Выполните `POST /auth/login` с `email` и паролем, скопируйте `access_token`.

3. Авторизация в Telegram боте: Найдите своего бота в Telegram, отправьте команду: `/token <ваш_access_token>`

4. Общение с LLM: Отправьте любое текстовое сообщение боту. Бот поставит запрос в очередь и ответит ответом LLM.


## Тестирование

1. Запуск тестов Auth Service

`docker-compose exec auth-service pytest -v`

2. Запуск тестов Bot Service

`docker-compose exec bot-service pytest -v`


## Демонстрация работы

### Auth Service

Endpoint POST /auth/register
![Alt text](/images/auth-register.png?raw=true "Optional Title")

Endpoint POST /auth/login
![Alt text](/images/auth-login.png?raw=true "Optional Title")

Endpoint GET /auth/me
![Alt text](/images/auth-me.png?raw=true "Optional Title")

Authorization screen
![Alt text](/images/authorization.png?raw=true "Optional Title")

Endpoint GET /health
![Alt text](/images/health.png?raw=true "Optional Title")


### Telegram bot

Чат с ботом
![Alt text](/images/chat.png?raw=true "Optional Title")

### Тестирование

Тестирование Auth Service
![Alt text](/images/auth-service-tests.png?raw=true "Optional Title")

Тестирование Bot Service
![Alt text](/images/bot-service-tests.png?raw=true "Optional Title")