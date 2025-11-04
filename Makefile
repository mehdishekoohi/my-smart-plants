# Makefile for My Smart Plants project

.PHONY: help test test-coverage lint format clean install install-dev run-webapp run-reporter

help:
	@echo "My Smart Plants - Available Commands:"
	@echo ""
	@echo "  make install      - Install production dependencies"
	@echo "  make install-dev  - Install development dependencies"
	@echo "  make test         - Run unit tests"
	@echo "  make test-coverage - Run tests with coverage report"
	@echo "  make lint         - Run code quality checks (pylint, flake8)"
	@echo "  make format       - Format code with black"
	@echo "  make clean        - Remove generated files and caches"
	@echo "  make run-webapp   - Run the Flask web application"
	@echo "  make run-reporter - Run the reporter service"
	@echo ""

install:
	pip install -r requirements.txt

install-dev:
	pip install -r requirements-dev.txt

test:
	pytest

test-coverage:
	pytest --cov=internals --cov-report=html --cov-report=term

lint:
	@echo "Running flake8..."
	flake8 app.py reporter.py internals/ --max-line-length=100 --exclude=__pycache__
	@echo ""
	@echo "Running pylint..."
	pylint app.py reporter.py internals/ --rcfile=.pylintrc

format:
	black app.py reporter.py internals/ tests/ --line-length=100

type-check:
	mypy app.py reporter.py internals/ --ignore-missing-imports

clean:
	@echo "Cleaning up..."
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type f -name ".coverage" -delete
	rm -rf htmlcov/
	rm -rf .pytest_cache/
	rm -rf .mypy_cache/
	rm -f email_output.html
	@echo "Clean complete!"

run-webapp:
	@echo "Starting Flask web application..."
	python app.py

run-reporter:
	@echo "Starting reporter service..."
	python reporter.py
