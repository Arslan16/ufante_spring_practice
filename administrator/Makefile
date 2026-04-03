.PHONY: tests


tests:
	@echo "Запускаем unit-тесты adminitrator..."
	PYTHONPATH=. pytest -v -s --cov=. --cov-report=term-missing --cov-branch ./tests
