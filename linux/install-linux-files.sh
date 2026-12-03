#!/bin/bash
set -euo pipefail

echo 'Installing Linux files...'

# Lets the Interview Mode extension in apps/interview-mode-extension start scripts/interview-mode.
# Chrome needs an absolute path in this file and does not expand $HOME.
chrome_hosts="$HOME/.config/google-chrome/NativeMessagingHosts"
mkdir -p "$chrome_hosts"
sed "s|@HOME@|$HOME|" "$HOME/.dotfiles/config/chrome/com.islomar.interview_mode.json" \
    > "$chrome_hosts/com.islomar.interview_mode.json"
