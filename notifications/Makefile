.PHONY: tests test-db clean-db

POSTGRES_CONTAINER = notifications_db
POSTGRES_IMAGE = postgres:15.17
POSTGRES_PORT = 5466
DB_NAME = notifications_db
DB_USER = postgres
DB_PASSWORD = postgres

# 1. Поднять тестовую базу и запустить тесты
# Запуск из директории, в которой находится этот Makefile
tests: test-db
	@echo "Запускаем unit-тесты notifications..."
	DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5466/notifications_db \
	PYTHONPATH=. pytest -v -s --cov=. --cov-report=term-missing ./tests

# 2. Поднять тестовую Postgres
test-db:
	@echo "Поднимаем тестовую Postgres для notifications..."
	-docker stop $(POSTGRES_CONTAINER) || true
	-docker rm $(POSTGRES_CONTAINER) || true
	docker run -d --name $(POSTGRES_CONTAINER) -p $(POSTGRES_PORT):5432 \
		-e POSTGRES_DB=$(DB_NAME) \
		-e POSTGRES_USER=$(DB_USER) \
		-e POSTGRES_PASSWORD=$(DB_PASSWORD) \
		$(POSTGRES_IMAGE)
	@echo "Ждем пока база стартует..."
	# ждем пока база реально готова
	@sleep 1 \
	&& until docker exec $(POSTGRES_CONTAINER) pg_isready -U $(DB_USER); do \
		echo "Ждем PostgreSQL..."; sleep 1; \
	done


# 3. Очистка
clean-db:
	docker stop $(POSTGRES_CONTAINER) || true
	docker rm $(POSTGRES_CONTAINER) || true
