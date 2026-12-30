.DEFAULT_GOAL := help

.PHONY: help
help: ## List the targets
	@grep -hE '^[a-z-]+:.*## ' $(MAKEFILE_LIST) | awk -F ':.*## ' '{ printf "%-24s %s\n", $$1, $$2 }'

.PHONY: test
test: ## Run the automated tests
	/usr/bin/python3 -B -m unittest discover -s tests
	node --test tests/*.test.js

UNITS := $(HOME)/.config/systemd/user

.PHONY: chrome-freeze-install
chrome-freeze-install: ## Install and start the Chrome freeze recorder service
	test -d $(UNITS)
	test -e $(UNITS)/chrome-freeze-recorder.service || ln -s $(CURDIR)/config/systemd/user/chrome-freeze-recorder.service $(UNITS)/
	systemctl --user daemon-reload
	systemctl --user enable --now chrome-freeze-recorder.service
	systemctl --user --no-pager status chrome-freeze-recorder.service

.PHONY: chrome-freeze-snapshot
chrome-freeze-snapshot: ## Save a snapshot of Chrome during a freeze
	scripts/chrome-freeze snapshot

.PHONY: ssd-backup-install
ssd-backup-install: ## Install and start the daily backup to the external SSD
	test -d $(UNITS)
	test -e $(UNITS)/ssd-backup.service || ln -s $(CURDIR)/config/systemd/user/ssd-backup.service $(UNITS)/
	test -e $(UNITS)/ssd-backup.timer || ln -s $(CURDIR)/config/systemd/user/ssd-backup.timer $(UNITS)/
	systemctl --user daemon-reload
	systemctl --user enable --now ssd-backup.timer
	systemctl --user --no-pager list-timers ssd-backup.timer

.PHONY: ssd-backup
ssd-backup: ## Back up to the external SSD now
	systemctl --user start ssd-backup.service

.PHONY: ssd-backup-status
ssd-backup-status: ## List the snapshots on the external SSD
	scripts/ssd-backup status
