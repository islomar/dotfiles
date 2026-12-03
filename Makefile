.DEFAULT_GOAL := help

.PHONY: help
help: ## List the targets
	@grep -hE '^[a-z-]+:.*## ' $(MAKEFILE_LIST) | awk -F ':.*## ' '{ printf "%-12s %s\n", $$1, $$2 }'

.PHONY: test
test: ## Run the automated tests
	/usr/bin/python3 -B -m unittest discover -s tests
	node --test tests/*.test.js
