install:
	pip install -e .

run:
	uvicorn app.main:app --reload

migrate:
	alembic upgrade head

docker-run:
	docker compose up --build
