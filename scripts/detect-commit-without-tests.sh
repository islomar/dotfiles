#!/usr/bin/env bash
#
# Called by the commit-msg hook (scripts/commit-msg.sh) with the message file.
# Rejects commits that add/modify source files
# without also adding/modifying corresponding test files.
# This encourages developers to include tests with their changes.
# To add a new language, define appropriate SOURCE, TEST, and IGNORE patterns and call the check function `check_for_tests_in_commit_for_language` for those patterns.
#

set -euo pipefail

REFACTOR_SUBJECT_PATTERN='^refactor(\([^)]*\))?!?: '

function main {
  skip_refactoring "${1:-}"
  get_staged_files
  PWD="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
  "$PWD/detect-files-without-tests.sh" "$STAGED_FILES" "pre-commit"
  exit 0
}

# A refactoring changes no behaviour, so it needs no new test.
# The commit-msg hook passes the message file; the subject line decides.
function skip_refactoring {
  local message_file="$1"
  if [[ -n "$message_file" && "$(head -n 1 "$message_file")" =~ $REFACTOR_SUBJECT_PATTERN ]]; then
    exit 0
  fi
}

function get_staged_files {
  # A merge commit brings in changes that were checked when they were committed
  if git rev-parse --quiet --verify MERGE_HEAD >/dev/null; then
    exit 0
  fi

  STAGED_FILES=$(git diff --cached --name-only --diff-filter=ACMR)

  if [ -z "$STAGED_FILES" ]; then
    exit 0
  fi
}

main "$@"
