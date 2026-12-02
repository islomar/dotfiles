#!/bin/bash
#
# Logic of the pre-commit hook: secret scan, test detection, doctoc TOC update, rumdl and Vale on staged Markdown.
# The Markdown steps run only in my own repositories (is-own-repository.sh).
# Then runs the repo's own .git/hooks/pre-commit, if present.
#
set -euo pipefail

script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
. "$script_dir/load-tool-paths.sh"

bash "$script_dir/detect-secrets.sh"
bash "$script_dir/detect-commit-without-tests.sh"
if bash "$script_dir/is-own-repository.sh"; then
	bash "$script_dir/generate-markdown-toc.sh"
	bash "$script_dir/check-markdown.sh" --staged
else
	echo "Skipping the Markdown checks: this repository belongs to someone else." >&2
fi
bash "$script_dir/run-local-git-hook.sh" pre-commit "$@"
