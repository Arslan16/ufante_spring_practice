## 16.03.2026 14:29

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
