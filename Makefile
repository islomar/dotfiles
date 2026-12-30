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

# The off-site disk uses the SSD backup script with its own config and state. No timer: the disk is normally elsewhere.
OFFSITE := SSD_BACKUP_CONFIG_DIR=$(HOME)/.config/offsite-backup SSD_BACKUP_STATE_DIR=$(HOME)/.local/state/offsite-backup scripts/ssd-backup

.PHONY: offsite-backup-init
offsite-backup-init: ## Create the repository on the off-site disk
	$(OFFSITE) init

.PHONY: offsite-backup
offsite-backup: ## Back up to the off-site disk, thin out old snapshots and check
	$(OFFSITE) status
	$(OFFSITE) daily

.PHONY: offsite-backup-status
offsite-backup-status: ## List the snapshots on the off-site disk
	$(OFFSITE) status

.PHONY: cloud-backup-install
cloud-backup-install: ## Install and start the daily backup of documents to the cloud
	test -d $(UNITS)
	test -e $(UNITS)/cloud-backup.service || ln -s $(CURDIR)/config/systemd/user/cloud-backup.service $(UNITS)/
	test -e $(UNITS)/cloud-backup.timer || ln -s $(CURDIR)/config/systemd/user/cloud-backup.timer $(UNITS)/
	systemctl --user daemon-reload
	systemctl --user enable --now cloud-backup.timer
	systemctl --user --no-pager list-timers cloud-backup.timer

.PHONY: cloud-backup
cloud-backup: ## Back up documents to the cloud now
	systemctl --user start cloud-backup.service

.PHONY: cloud-backup-list
cloud-backup-list: ## Show what the cloud backup includes, without uploading
	scripts/cloud-backup list

.PHONY: cloud-backup-status
cloud-backup-status: ## List the snapshots in the cloud
	scripts/cloud-backup status
