#!/bin/bash
#
# Claude Code PostToolUse hook for Edit and Write on Markdown files.
# Updates the doctoc table of contents, then runs rumdl with --fix.
# Issues rumdl cannot fix go to stderr with exit code 2, so Claude sees them and fixes them before commit time.
# Files in other people's repositories are left alone (is-own-repository.sh).
# Vale is left to the pre-commit hook: it is slow and only reports.
# Stdin: the hook payload as JSON. Settings: ~/.claude/settings.json, hooks.PostToolUse.
#
set -uo pipefail

file="$(jq -r '.tool_input.file_path // .tool_response.filePath // empty')"
case "$file" in
*.md | *.markdown) ;;
*) exit 0 ;;
esac
[[ -f "$file" ]] || exit 0

script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=/dev/null
. "$script_dir/load-tool-paths.sh"

# Reformatting a whole file would bury a small change to someone else's project.
(cd "$(dirname "$file")" && bash "$script_dir/is-own-repository.sh") || exit 0

if grep -q 'START doctoc' "$file" && [[ -x "$HOME/.local/bin/doctoc" ]]; then
	"$HOME/.local/bin/doctoc" "$file" >/dev/null 2>&1 || true
fi

command -v rumdl >/dev/null 2>&1 || exit 0

# rumdl looks for a project config from the working directory.
cd "$(dirname "$file")" || exit 0
# Without --cache-dir, rumdl writes .rumdl_cache into the working directory, such as a skill folder.
repo_root="$(git rev-parse --show-toplevel 2>/dev/null)" || exit 0
if ! output="$(rumdl check --fix --cache-dir "$repo_root/.rumdl_cache" "$file" 2>&1)"; then
	printf 'rumdl found issues it could not fix in %s:\n%s\n' "$file" "$output" >&2
	exit 2
fi
exit 0
