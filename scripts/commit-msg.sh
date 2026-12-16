#!/bin/bash
#
# Logic of the commit-msg hook: rejects commits with source changes but no test changes, except refactorings.
# It runs here and not in pre-commit because only commit-msg sees the message that marks a refactoring.
# Then runs the repo's own .git/hooks/commit-msg, if present.
# $1: the file that holds the commit message.
#
set -euo pipefail

script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
. "$script_dir/load-tool-paths.sh"

bash "$script_dir/detect-commit-without-tests.sh" "$1"
bash "$script_dir/run-local-git-hook.sh" commit-msg "$@"
