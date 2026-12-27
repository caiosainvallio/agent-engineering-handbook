PYTHON ?= python3
.PHONY: check build preview
check:
	$(PYTHON) -B -m unittest discover -s evaluation -v
	$(PYTHON) scripts/check.py
	$(PYTHON) -m unittest discover -s tests -v
	$(PYTHON) book/lab.py
	$(PYTHON) reference/ci.py
	cd investigation && $(PYTHON) -m unittest discover -s tests -v
	$(PYTHON) labs/check.py labs/solution.py --extra
	$(PYTHON) scripts/verify_practice.py
build: check
	quarto render book
	$(PYTHON) scripts/check.py --html
preview: check
	quarto preview book
