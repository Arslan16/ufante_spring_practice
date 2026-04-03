.PHONY: test_all test client notifications authorize administrator news plea


SERVICES = client notifications authorize administrator news plea
test_all:
	@echo "Запуск всех тестов"
	@for service in $(SERVICES); do \
		$(MAKE) -C $$service tests; \
	done

test:
	@echo "Запуск тестов для $(filter-out $@,$(MAKECMDGOALS))"
	@for service in $(filter-out $@,$(MAKECMDGOALS)); do \
		$(MAKE) -C $$service tests; \
	done

start:
	docker-compose up --build


start-daemon:
	docker-compose up --build -d


recreate:
	docker-compose down -v
	docker-compose up --build


$(SERVICES):
	@:
