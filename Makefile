
.PHONY: install run debug clean lint lint-strict

install:
	python3 -m pip install flake8 mypy

run:
	python3 a_maze_ing.py

debug:
	python3 -m pdb a_maze_ing.py

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type d -name ".mypy_cache" -exec rm -rf {} +
	find . -type d -name ".pytest_cache" -exec rm -rf {} +
	@echo "Clean completed."

lint:
	flake8 . --exclude=.venv,venv,env,__pycache__
	mypy . --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs --exclude '(^|/)(\.venv|venv|env|__pycache__)/'

lint-strict:
	flake8 . --exclude=.venv,venv,env,__pycache__
	mypy . --strict --exclude '(^|/)(\.venv|venv|env|__pycache__)/'
