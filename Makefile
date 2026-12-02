.PHONY: install dev test docker

install:
	pip install -r requirements.txt

dev:
	python run.py

test:
	pytest backend/tests -v

docker:
	docker compose up --build
