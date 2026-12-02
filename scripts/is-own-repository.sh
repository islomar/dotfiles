#!/bin/bash
#
# Exits 0 when the current repository is mine, and 1 when it belongs to someone else.
# The pre-commit hook and the Claude Code Markdown hook use it to leave other people's Markdown alone.
#
# A repository is someone else's when its `origin` or `upstream` remote has another owner.
# `upstream` covers forks: my copy is `origin`, and the original project is `upstream`.
# A repository without those remotes, or with a local path as remote, is mine.
#
# Override it in one repository: git config dotfiles.ownRepository true|false
#
set -euo pipefail

OWN_ACCOUNTS=("islomar" "islomar-software-garden")

main() {
	local override remote url owner
	override="$(git config --type=bool --get dotfiles.ownRepository || true)"
	case "$override" in
	true) exit 0 ;;
	false) exit 1 ;;
	esac

	for remote in origin upstream; do
		url="$(git remote get-url "$remote" 2>/dev/null)" || continue
		owner="$(url_owner "$url")"
		[[ -z "$owner" ]] || is_own_account "$owner" || exit 1
	done
}

# The first folder of the path in https://host/owner/repo, ssh://git@host/owner/repo and git@host:owner/repo.
# Prints nothing for a local path.
url_owner() {
	if [[ "$1" =~ ^[a-z+]+://[^/]+/+([^/]+)/ && "$1" != file://* ]]; then
		printf '%s' "${BASH_REMATCH[1]}"
	elif [[ "$1" != *://* && "$1" =~ ^[^/:]+:/*([^/]+)/ ]]; then
		printf '%s' "${BASH_REMATCH[1]}"
	fi
}

is_own_account() {
	local account owner
	owner="$(printf '%s' "$1" | tr '[:upper:]' '[:lower:]')"
	for account in "${OWN_ACCOUNTS[@]}"; do
		[[ "$owner" != "$account" ]] || return 0
	done
	return 1
}

main
