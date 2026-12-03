test:
	python -m pytest tests/test_financial_model.py -q

run:
	cd ./flaskapi python app.py

test-model:


test-model:
	uv run pytest
	uv run rasa train