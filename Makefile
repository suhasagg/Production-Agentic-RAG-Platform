up:
	docker compose up --build
down:
	docker compose down -v
python-test:
	cd python-rag && pytest -q
java-test:
	cd java-rag && mvn test
eval:
	cd evals && python evaluate.py
