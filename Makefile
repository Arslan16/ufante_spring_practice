.PHONY: all test-unit clean

# 2. Unit-тесты всех сервисов
test-unit:
	@echo "Запуск unit-тестов authorize..."
	$(MAKE) -C authorize tests
	$(MAKE) -C administrator tests

# 5. Очистка временных файлов/артефактов
clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type d -name ".pytest_cache" -exec rm -rf {} +
