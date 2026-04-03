.PHONY: tests


tests:
	@echo "Запускаем unit-тесты client..."
	RATE_LIMIT=1000/1second PYTHONPATH=. pytest -v -s --cov=. --cov-report=term-missing --cov-branch ./tests
