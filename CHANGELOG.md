## 1.1.0 / 16.03.2026 14:290

####  Added

#### Changed

#### Fixed

1. Создал структуру файлов и папок
2. В каждую папку добавил `main.py` (Чтобы в репозитории создались папки)
3. В `plea.main` создал простейший lifespan для запуска FastAPI и создания таблиц, подключения `api_rt`
4. В `plea.database_utils.plea` создал менеджер заявок в котором написал методы `get_list` и `create_plea`
5. В `plea.tests.factories` создал тестовый движок и генератор заявок
6. В `plea.tests.test_database_utils` создал необходимые фикстуры pytest
7. В `plea.api` создал обработчики пути `/api/list` и `/api/create`
8. В `plea.config` написал создание sqlalchemy engine, StaticFiles для FastAPI, извлечение переменных окружения 
9. В `plea.dependencies` описал зависимость `async_session_generator` (Создание сессии с бд)
10. В `plea.dependencies` описал зависимость `get_plea_manager` - создание менеджера заявок на каждый запрос
11. В `plea.dependencies` создал заготовку под будущую проверку авторизации - `authenticate_user`
12. В `plea.models` описал таблицы базы данных - `plea` `plea_statuses` `plea_types`
13. В `plea.schemas` описал pydantic модель для создания заявки - `CreatePlea`
14. В корне проекта создал `compose.yml` в котором описал контейнер базы данных для сервиса заявок и контейнер для самого сервиса заявок
15. В корне проекта создал файлы `recreate` и `start` - скрипты для быстрого запуска проекта


## 17.03.2026 12:54

Сервис авторизации назвал - `authorize`. Модуль `core` оставил для общих функций

1. В `authorize.main` создал простейший lifespan для запуска FastAPI и создания таблиц, подключения `api_rt`
2. В `authorize.config` создал `engine` и `sessionmaker`
3. В `authorize.database_utils` описал `UsersManager` с методами `is_user_exists`, `create_user`, `is_password_correct`, `get_user_id`
4. В `authorize.dependencies` описал зависимость `get_current_user` для проверки `jwt` токена и получения `user_id`
5. В `authorize.dependencies` описал зависимость `get_users_manager` - создание менеджера пользователей на каждый запрос
6. В `authorize.models` описал таблицу `users`
7. В `authorize.schemas` описал модели для регистрации пользователя и проверки логина - `LoginDataModel`
8. В `authorize.utils` создал методы `create_access_token` и `decode_access_token` для работы с `jwt`
9. В `plea` папку `database_utils` превратил в файл `database_utils.py`
10. В `plea.dependencies` реализовал метод `authenticate_user` но не тестировал


## 18.03.2026 14:32

1. В `plea.api` добавил `endpoint` - `/types` для получения типов возможных заявок
2. В `plea.config` удалил `STATIC_FILES` и `TEMPLATES`, `AUTHORIZE_URL`
3. В `plea.dependencies` в `get_plea_manager` добавил  `commit`
4. В `plea.database_utils` убрал `session.begin` - commit перенес (см. пункт 3)
5. В `plea.main` убрал добавление `/static` 
6. В `plea.models` добавил поле `adress` к таблице `plea`
7. В `client.main` создал простейший lifespan для запуска FastAPI и создания таблиц, подключения ` client_rt`
8. В `client.static` и `client.templates` добавил html страницы и стили и js к ним
9. В `client.config` написал создание StaticFiles и Jinja2Templates для FastAPI, извлечение переменных окружения 
10. В `client.handlers` описал `endpoint` `/login` - выдачу страницы логина и проверку авторизации через запрос к сервису авторизации
11. В `client.handlers` описал `endpoint` `/` - выдачу главное страницы клиента с проверкой авторизации через запрос к сервису авторизации
12. В `client.handlers` описал `endpoint`- `/plea` и `/newplea` - выдачу страницы заявок и заготовку для страницы создания заявок (через запрос к сервису заявок)
13. В `client.handlers` описал `endpoint` - `registration` для регистрации с отправкой запроса в сервис авторизации
14. В `client.utils` описал функцию `transfer_cookie` для передачи `cookie` от одного запроса другому
15. В `core.dependencies` перенес зависимость `authenticate_user`


## 19.03.2026 11:59

1. Разделили `client.handlers` на 2 файла в новой папке `handlers` - `auth_client_handlers.py` и `unauth_client_handlres.py`
2. В `client.handlers.auth_client_handlers` добавил метод `plea_fields_post_handler` -  делает запрос к сервису заявок и получает необходимые для заполнения поля заявки
3. Добавил в `client.templates.plea` файл `fillingout.html` - содержит поля необходимые для заполнения заявки
4. Создал `client.schemas` и добавил туда `PleaType` - модель для получения типа заявки
5. В `plea.api` создал `endpoint` `/type_fields` - для получения полей необходимых для заполнения
6. В `plea.database_utils` создал метод `plea_fields_post_handler` который возвращает список полей с русскими названиями для заполнения
7. В `plea.models` создал словарь `DICT_TRANSLATIONS` для переводов полей базы данных на русский язык и обратно


## 19.03.2026 15:27

1. В `core.config` добавил `limiter` и `RATE_LIMIT` для ограничения запросов к API
2. В `authorize.api` добавил `limiter` для `endpoint`  `/check`
3. В `client.handlers.auth_client_handlers` реализовал enpoint `/create_plea`
4. В `client.handlers.auth_client_handlers` везде добавил `limiter`
5. В `client.main` и `authorize.main` `plea.main` добавил `SlowAPIMiddleware`
6. В `plea.api` доработал `endpoint` `/create` - добавил определение id статуса, передачу адреса при создании
7. В `plea.database_utils` создал метод `get_status_id` и доработал метод `get_list` - стал делать `join` по 3 таблицам и перевод `datetime` в `str`
8. В `plea.schemas` сделал возможным передачу русских полей и их перевод прямо в модели


## 23.03.2026 11:46

1. В `authorize.api` в `endpint` `/login` POST стал кодировать в jwt словарь `{"id": ..., "role": ...}` вместо простого id
2. В `authorize.api` в `endpoint` `/check` стал возвращать дополнительно `role`, помимо ok и id
3. В `authorize.dependencies` `get_current_user` стал проверять наличие `role` в payload. Стал возвращать объект `core.schemas.User` вместо простого id
4. В `authorize.models` в таблицу `users` добавил поле `role` (TEXT)
5. В `authorize.database_utils` создал класс `UserStatuses` описывающий возможные статусы пользователей
6. Перенес `transfer_cookie` из `client.utils` в `core.utils`. (`client.utils` удалил)
7. Создал `core.schemas` где описал модель `User`
8. В `core.dependencies` в методе `authenticate_user` стал проверять наличие `role` и стал возвращать объект `core.schemas.User` вместо простого id
9. В `plea.api` в `endpoint` `/list` стал делать проверку по `role`
10. В `plea.database_utils` в методе `create_user` создал аргумент `role` который по умолчанию равен `client`
11. В `plea.database_utils` в методе `get_list` сделал опциональным аргумент `user_id`
12. Начал делать сервис `administrator`. Создал структуру файлов и папок. Перенес `static` и `templates` из сервиса клиента


## 23.03.2026 13:06

Заработал вывод списка всех заявок в WEBUI администратора

1. В `plea.database_utils` в `get_list` сделал дополнительно извлечение `user_id`
2. В `plea.handlers.unauth_admin_handlers` удалил `endpoint` на `/register`
3. В `administrator.static.css` перенес `plea.css` из сервиса клиента
4. В `administrator.static.js` перенес `index.js` из сервиса клиента
5. в `administrator.templates` из сервиса клиента перенес `index.html` и `plea/index.html`


## 24.03.2026 11:46

Открывается модальное окно в WEBUI администратора для редактирования записи. (Без сохранения)

1. В `plea.api` добавил `endpoint` `/get_plea` для извлечения единичной записи по `id`
2. В `plea.database_utils` добавил метод `get_plea_by_id` для извлечения единичной записи по `id`
3. В `plea.schemas` создал модель `PleaId` хранящую `id` записи
4. Из `authorize.database_utils` перенес класс `UserStatuses` в модель `core.schemas.User`


## 24.03.2026 14:02

реализовал сохраннение через модальное окно в webui админа

1. В `administrator.handlers.auth_admin_handlers` создал `endpoint` `/save_plea`. В  `endpoint`  `POST` `/plea` сделал возвращение еще `row_id` в `JSONResponse`
2. В `core.schemas` переименовал `User` в `UserContext`
3. В `plea.api` создал `endpoint` `/update` для обновления записи
4. В `plea.schemas` создал модель `UpdatePlea`


## 25.03.2026 11:50

1. В `administrator.handlers.auth_admin_handlers` в `plea_post_handler` добавил обработку негативного сценария (`"ok": False`) и выдачу иного Template
2. Добавил файл `administrator.templates.plea.modal_error.html`
3. Переписал `compose.yml` на использование файла `.env`


## 25.03.2026 13:42

1. Добавил описание функции в `administrator.handlers.auth_admin_handlers` в `endpoint` `/save_plea`
2. Добавил описание функции в `plea.api` в `endpoint` `/update`
3. Написал простейший `main.py` и `config.py`, `Dockerfile` для сервиса `notifications`
4. В `notifications.models` описал теоритическую модель `UserSubscription`
5. В `notifcations.manager` описал `NotificationManager` для отправки уведомлений
6. В `notifications.database_utils` написал заглушку под будущий `SubscriptionManager`
7. В `notifications.dependencies` описал зависимости - `async_session_generator` `get_notification_manager` `get_subscription_manager`


## 26.03.2026 11:43

1. Добавил логику запроса разрешения на уведомления и показ из MVP в `client.static.js`
2. В `client.handlers.auth_client_handlers` добавил `endpoint` - `/subscribe` и `/vapid_key`
3. Очистил `notifications` и оставил минимальный main.py для запуска


## 26.03.2026

1. В модуле клиента сделал запрос разрешения на уведомления и отправку данных в сервис уведомления
2. В `authorize.api` убрал `limiter` на `endpoint` `/check`
3. В `notifications.api` реализовал `endpoint` `/vapid_key` и `/subscribe`
4. В `notifications.database_utils` реализовал у `SubscriptionManager` методы `is_subscription_exists` и 
`create_subscription`
5. Вернул `notifications.manager` из комита от `25.03.2026 13:42`
6. В `notifications.models` описал принципиально новую модель `UserSubscriptions`
7. В `notifications.schemas` описал pydantic модели для данных которые отправляет браузер в ответ на разрешение пользователя
8. В `plea` разделил `database_utils` на `plea` и `users` (В `plea` старый `PleaManager`. В `users` новый `UsersManager`)
9. В `plea.models` описал таблицу `UsersTable` которая хранит пользователей (id и role) паралельно с сервисом авторизации
10. В `plea.database_utils.users` описал менеджер `UsersManager` который отвечает за управления пользователями в сервисе заявок
11. В `plea.api` сделал отправку уведомления при создании новой заявки
12. В `plea.dependencies` описал зависимости `get_users_manager` (Менеджер пользователей) и `auto_upsert_user` для автообновления данных в таблице пользователей сервиса заявок
13. В `plea.notify` описал методы `_send_notification` и `send_notification` для асинхронной отправки запроса в сервис уведомлений


## 27.03.2026 13:09

1. В `administrator.handlers.auth_admin_handlers` в `endpoint` `POST` `/plea` добавил извлечение возможных статусов заявок
2. В `administrator.templates.plea` сделал `combobox` для статусов заявок
3. В `notifications.api` реализовал `endpoint` `/notify` для отправки уведомлений
4. В `notifications.database_utils` сделал функцию `get_subscription_info_by_user_id` для получения информации о подписках пользователя
5. В `notifications.database_utils` сделал функцию `delete_subscription` для удаления неактуальных `endpoints` у пользователя
6. В `notifications.manager` сделал функцию `gen_subscription_data` для генерации запрашиваемой сервером браузера структуры данных для отправки уведомлений
7. В `notifications.schemas` создал pydantic модель `Notification` для `endpoint` `/notify`
8. В `plea.database_utils.plea` создал функицю `get_avalaible_statuses` для получения возможных статусов заявок
9. В `plea.api` в `endpoint` `/create` добавил передачу `cookie` при отправке уведомления
10. В `plea.api` добавил отправку уведомления клиенту при обновлении заявки
11. В `plea.api` добавил `/endpoint` `/statuses` для возможности получения возможных статусов заявок для админа
12. В `plea.notify` изменил интерфейс функции `notify` под запрашиваемую сервером браузера структуры данных для отправки уведомлений и совместимости с `/notify` у сервиса уведомлений


## 27.03.2026 20:53

1. Удалил `core`, все необходимые для работы функции и переменные продублировал в каждый сервис
2. В `requestPermission` в `client.static.js.notifications.js` и `administrator.static.js.notifications.js` добавил `try` `catch`


## 28.03.2026 23:33

Заработал `ELK Stack` - логируются сервисы `administrator` и `authorize`

1. Добавил в `compose.yml` сервисы ELK и переменные окружения `LOGSTASH_HOST` и `LOGSTASH_PORT` для каждого приложения
2. Для сервисов `administrator` и `authorize` (Для каждого в папках конкретного сервиса):
    - Написал логер в `logger.py`
    - В `config` добавил переменные `LOGSTASH_HOST` и `LOGSTASH_PORT`
    - В `handlers` / `api` логировал события в каждом `endpoint`
3. В `notifications.api` в `notify_post_handler` 2 вложенных `if` объединил через `and`
4. Пересобрал `conf.logstash.logstash.conf`


## 29.03.2026 19:45

1. В `client.handlers.auth_client_handlers` `endpoint` `/newplea` переименовал в `types`
2. Для сервисов `client` и `notifications` (Для каждого в папках конкретного сервиса):
    - Написал логер в `logger.py`
    - В `config` добавил переменные `LOGSTASH_HOST` и `LOGSTASH_PORT`
    - В `handlers` / `api` логировал события в каждом `endpoint`
3. В `notifications.database_utils` в `except` заменил `print` на `logger.exception`


## 29.03.2026  23:02

1. В `plea` создал `logger`
2. В `plea.config` добавил переменные `LOGSTASH_HOST` и `LOGSTASH_PORT`


## 30.03.2026 10:47

1. В `administrator.main` в `exception_handler` добавил `return JSONResponse`
2. В `authorize.main` добавил `@app.exception_handler(Exception)` (Крайний обработчик всех исключений)
3. В `client.main` добавил `@app.exception_handler(Exception)` (Крайний обработчик всех исключений)
4. В `notifications.main` добавил `@app.exception_handler(Exception)` (Крайний обработчик всех исключений)
5. В `plea.main` добавил `@app.exception_handler(Exception)` (Крайний обработчик всех исключений)
6. В `plea.database_utils.plea` и `plea.database_utils.users` использовал `logger.exception` вместо `print` в блоке `except`
7. В `plea.database_utils.plea` в `get_plea_types` и `get_avalaible_statuses` заменил `return scalars()` на `return list(scalars().all())`
8. В `plea.api` логировал события в каждом `endpoint`


## 30.03.2026 15:50

1. В `plea.dependencies` в `auto_upsert_user` `print` заменил на `logger.exception`
2. Разработал сервис `news` (`endpoints` - `/list`, `/create`, `/get_news`)
3. В `administrator.auth_admin_handlers` создал `endpoint` - `/news` `/create_news (POST/GET)` `/read_news`
4. В `administrator.config` добавил переменную `NEWS_SERVICE_URL`
5. В `administrator.static` и `administrator.templates` сделал `UI` для создания новостей и показа списка новостей
6. В `client.static` и `client.templates` сделал `UI` для создания новостей и показа списка новостей
7. В `client.config` добавил переменную `NEWS_SERVICE_URL`
8. В `client.handlers.auth_client_handlers` создал `endpoint` `/news` и `/read_news`


## 31.03.2026 13:00

1. В `news.api` реализовал `endpoint` `/delete` и `/update` для удаления и обновления новости
2. В `news.database_utils.news` реализовал функции `delete_news_by_id` и `update_news_by_id` для удаления и обновления новости в бд
3. В `news.schemas` для `CreateNews` добавил каждому свойству аргумент `min_length=1`
4. В `news.schemas` для `UpdateNews` добавил каждому свойству аргумент `min_length=1` и убрал аргумент `alias`
5. В `administrator.handlers.auth_admin_handlers` добавил `endpoint` `/delete_news` и `/update_news` для удаления и обновления новости
6. В `administrator.handlers.auth_admin_handlers` переименовал `endpoint` `/create_news` на `GET` в `/news_editor`
7. В `client.dependencies` и `administrator.dependencies` в `authenticate_user` добавил проверку на `role`
8. В `administrator.templates` и `administrator.static` добавил логику для редактирования и удаления новости (+Рефакторинг)
9. В `client.static.js.news` провел рефакторинг на манер `administrator.static.js`


## 01.04.2026 15:45

1. Начал писать тесты в `authorize.tests`
2. В `authorize.config` добавил значения по умолчанию для `JWT_SECRET` и `LOGSTASH_PORT`
3. Создал `Makefile` в корне и `authorize`


## 02.04.2026 13:01

1. Написал тесты для `administrator` в `tests`
2. Переписал тесты в `authorize` на использование `test_engine` и фикстуры для приложения `FastAPI` вместо объявления в каждой функции
3. Создал `Makefile` в `administrator`
4. В `administrator.config` вернул значения по умолчанию в `os.getenv`


## 02.04.2026 15:26

1. Написал тесты для `news` в `tests`
2. Создал `Makefile` в `news`
3. В `news.config` вернул значения по умолчанию в `os.getenv`
4. Написал тесты для `news` в `tests`
5. Создал `Makefile` в `plea`
6. В `plea.config` вернул значения по умолчанию в `os.getenv`
7. Написал тесты для `notifications` в `tests`
8. Создал `Makefile` в `notifications`
9. В `notifications.config` вернул значения по умолчанию в `os.getenv`
10. В `notifications.database_utils.get_subscription_info_by_user_id` заменил `return scalars()` на `return list(scalars().all())`
11. В `news.database_utils.users` и в `plea.database_utils.users` удалил функции `create_user` и `is_user_exists` т.к. не используются нигде
12. В `news.database_utils.users` и в `plea.database_utils.users` в `get_user_ids_by_status` в `except` передачу `role` сделал как `role.value` (fix)


## 03.04.2026 14:21

### Added

1. `client.tests` - тесты на модуль клиента
2. `client.Makefile`
3. В `administrator.tests.test_auth` добавил тестирование `endpoints` `/vapid_key` `/subscribe` `/news` `/news_editor`  `/create_news` `/update_news` `/delete_news` 
4. В `authorize.tests.test_api` добавил тестирование сценария успешного логина
5. В `plea.notify` в `_send_notification` добавил логирование события - запрос отправлен в сервис уведомлений

### Fixed
1. В `client.handlers.auth_client_handlers` `plea_fields_post_handler` в except добавил `plea_type_name=""`

# Практика Окончена!
