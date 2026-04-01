`Цель`: Требуется создать систему для взаимодействия жителя и управляющей компании.

**Функциональные требования**

1. Система должна позволять оповещать жителей о новостях и событиях.

2. Система должна позволять создавать заявки на сантехников и электриков

3. Система должна оповещать клиента в случае появления новости или изменения статуса заявки

<img src="schema.jpg">


Этот репозиторий стоит рассматривать как объединение 5 независимых репозиториев. Каждая папка - отдельный сервис(репозиторий)

1. `administrator` - сервис администратора (Веб UI, изменение статуса заявок, создание новостей)
2. `client` - сервис клиента (Веб UI, запрос на создание заявок, получение новостей)
3. `authorize` - сервис авторизации (Проверка токенов, создание пользователей)
4. `news` - сервис новостей (создание, выдача)
5. `plea` - сервис заявок (обработка и хранение заявок)
6. `notifications` - сервис уведомлений пользователя и других сервисов
7. `core` - модуль для общей логики (планируется использовать для каждого сервиса как `git submodule`)
Каждый сервис имеет свой `main.py` и Dockerfile и должен запускаться отдельно

### Пример .env файла

```conf
# ELK Stack
ELASTIC_SEARCH_PORT=9200
LOGSTASH_PORT=5000
KIBANA_PORT=5601

# authorize service
AUTHORIZE_DB_NAME=authorize_database
AUTHORIZE_DB_USER=postgres
AUTHORIZE_DB_PASSWORD=authorize_database
AUTHORIZE_DB_PORT=5410
AUTHORIZE_APP_HOST=0.0.0.0
AUTHORIZE_APP_PORT=8100

# plea service
PLEA_DB_NAME=plea_database
PLEA_DB_USER=postgres
PLEA_DB_PASSWORD=plea_database
PLEA_DB_PORT=5400
PLEA_APP_HOST=0.0.0.0
PLEA_APP_PORT=8000

# client service
CLIENT_HOST=0.0.0.0
CLIENT_PORT=8200

# administrator service
ADMIN_HOST=0.0.0.0
ADMIN_PORT=8300

# notifications service
NOTIFICATIONS_DB_NAME=notifications_database
NOTIFICATIONS_DB_USER=postgres
NOTIFICATIONS_DB_PASSWORD=notifications_database
NOTIFICATIONS_DB_PORT=5420
NOTIFICATIONS_APP_HOST=0.0.0.0
NOTIFICATIONS_APP_PORT=8400
```

### Пример launch.json для VSCode для подключения дебагера
```json
{
    "version": "0.2.0",
    "configurations": [
        {
            "name": "PyTest",
            "type": "debugpy",
            "request": "attach",
            "connect": {
                "host": "localhost",
                "port": 5678
            },
            "justMyCode": false
        }
    ]
}
```