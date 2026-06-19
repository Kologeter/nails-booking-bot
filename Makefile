.PHONY: help install install-dev lint format type test cov check precommit run docker-up docker-down

help:  ## Показать список команд
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-14s\033[0m %s\n", $$1, $$2}'

install:  ## Установить рантайм-зависимости
	pip install -r requirements.txt

install-dev:  ## Установить зависимости для разработки (линтеры, тесты)
	pip install -r requirements-dev.txt
	pre-commit install

format:  ## Отформатировать код (ruff format)
	ruff format .

lint:  ## Проверить линтером (ruff) + авто-фикс
	ruff check --fix .

type:  ## Проверка типов (mypy, курируемое ядро)
	mypy

test:  ## Запустить тесты
	pytest

cov:  ## Тесты с отчётом покрытия
	pytest --cov --cov-report=term-missing

check:  ## Полная проверка как в CI (lint + format + type + tests)
	ruff check .
	ruff format --check .
	mypy
	pytest

precommit:  ## Прогнать все pre-commit хуки по всем файлам
	pre-commit run --all-files

run:  ## Запустить бота локально (polling)
	python app.py

docker-up:  ## Поднять бота + PostgreSQL + Redis в Docker
	docker compose up --build

docker-down:  ## Остановить и удалить контейнеры
	docker compose down
