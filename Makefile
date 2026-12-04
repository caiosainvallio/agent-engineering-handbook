PYTHON ?= python3
.PHONY: check build preview
check:
	$(PYTHON) scripts/check.py
	$(PYTHON) -m unittest discover -s tests -v
	$(PYTHON) book/lab.py
build: check
	quarto render book
	$(PYTHON) scripts/check.py --html
preview: check
	quarto preview book
