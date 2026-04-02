.PHONY: tests

# 1. Поднять тестовую базу и запустить тесты
# Запуск из директории, в которой находится этот Makefile
tests:
	@echo "Запускаем unit-тесты adminitrator..."
	PYTHONPATH=. pytest -v -s --cov=. --cov-report=term-missing --cov-branch ./tests
