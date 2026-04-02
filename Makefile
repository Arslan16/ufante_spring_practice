.PHONY: all test-unit clean

# 2. Unit-тесты всех сервисов
test-unit:
	@echo "Запуск unit-тестов"
	$(MAKE) -C notifications tests
	$(MAKE) -C authorize tests
	$(MAKE) -C administrator tests
	$(MAKE) -C news tests
	$(MAKE) -C plea tests

# 5. Очистка временных файлов/артефактов
clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type d -name ".pytest_cache" -exec rm -rf {} +
