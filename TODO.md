<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->
**Table of Contents** *generated with [DocToc](https://github.com/thlorenz/doctoc)*

- [Claude to-do](#claude-to-do)
  - [Open](#open)
    - [Backups](#backups)
    - [Security](#security)
    - [System](#system)
    - [This repository](#this-repository)
    - [GitHub repositories](#github-repositories)
    - [Personal](#personal)
    - [Blog](#blog)
  - [Done](#done)

<!-- END doctoc generated TOC please keep comment here to allow auto update -->

# Claude to-do

The single list of pending work for Claude Code, across all repositories and sessions.
Start a session with "work through TODO.md".
When you finish a task, tick it, move it to Done, and add the commit hash or the date.

This repository is public.
Describe tasks without secrets, key identifiers, private folder names, names of other people, or the security state of any machine or account.
Never name a company or project the user worked for, and never name their private workspaces.
Details that break these rules go in `~/workspace/dotfiles-private/TODO.md`, in a private repository.

## Open

### Backups

- [ ] **Work through the Backups section of the private to-do file** (urgent) (`~/workspace/dotfiles-private/TODO.md`)
- [ ] **Decide which data-disk folders go to the cloud backup**
  - The folder list is in the private to-do file.
- [ ] **Shrink the cloud backup once an external disk takes the daily backups** (important)
  - Trigger: the user has an external hard disk in daily use as the main backup.
  - The cloud then keeps only data that is hard to replace.
    Large re-downloadable content leaves the cloud backup and stays on the external disk.
  - Steps: agree the new Déjà Dup include list with the user;
    apply it with `/usr/bin/gsettings`;
    run a backup and confirm a new snapshot;
    then remove old snapshots, run `restic prune`, and empty the cloud trash. Pruned files go to the trash and still count against the quota.
  - Check that the external disk backup covers every folder removed from the cloud before removing it.
- [ ] **Check the first full phone-photo backup** (`apps/phone-sync`). Due 2026-11-02.
  - Run `apps/phone-sync/setup-phone-sync.sh doctor`. The backup's last run must show `success`.
  - The backup folder must hold `DCIM`, `Pictures`, `WhatsApp` and `Telegram`, about 5 GB in total.
- [ ] **Confirm the phone photos are in a cloud snapshot** (`apps/phone-sync`)
  - The originals in `~/Pictures/Phone` fall under `$HOME`, which Déjà Dup already backs up every 3 days.
    The daily copy on the data disk stays out of the cloud on purpose: it would upload the same 5 GB twice.
  - Done when a Déjà Dup snapshot after 2026-11-01 14:12 restores a file from `~/Pictures/Phone/WhatsApp`.
  - Keep `~/Pictures/Phone` in the include list when the task above shrinks the cloud backup.
- [ ] **Review FreeFileSync before its next run**
  - Reorganized the data disk on 2026-10-31.
    The preview will show large deletions and copies.
  - The steps for the backup disk are in the private to-do file.

### Security

- [ ] **Work through the Security section of the private to-do file** (`~/workspace/dotfiles-private/TODO.md`)

### System

- [ ] **Partition and format the 2 TB external SSD** (`linux/external-ssd.md`)
  - Trigger: the user knows whether the drive will also serve a MacBook, or wants to start the Linux backups.
  - Check first whether the 2023 SanDisk firmware bug affects this drive.
  - Then the cloud-backup task in Backups can start.
- [ ] **Follow the pull request that adds a finish sound to the StreamController Pomodoro Timer plugin**
  - The link is in the private to-do file.
  - Once the maintainer merges and releases it: update the plugin from the Store, set the sound in the key's settings,
    then remove `apps/streamcontroller/patches/pomodoro-finish-sound.patch` and its step in `scripts/install_elgato_stream_deck.sh`.
- [ ] **Test the UPS shutdown on low battery** (README, section "Shutdown on low battery")
  - Do it at the end of a working day, with all work saved: the laptop shuts down and the UPS cuts its outputs for a moment.
  - Run `sudo upsmon -c fsd`.
    It acts as if the battery were critical: it sets `FSD` on the UPS and runs `/sbin/shutdown -h +0`.
  - Done when the laptop shuts down cleanly, the UPS outputs come back on, and after boot `systemctl is-active nut-monitor` prints `active`.
  - Also unplug the UPS for 20 seconds once, to check that `notify-ups-office` shows "on battery" and "mains power back".
- [ ] **Remove the VS Code X11 workaround once the dead-key bug is fixed**
  - On Wayland, VS Code drops shortcuts on dead keys, such as `` Ctrl+` `` on a Spanish layout.
  - Trigger: <https://github.com/microsoft/vscode/issues/282752> is closed as fixed and the installed version includes the fix.
  - Test first: quit VS Code, run `/usr/bin/code --ozone-platform=wayland`, click in a file and press `` Ctrl+` ``.
  - Then delete `~/.local/bin/code`, `~/.local/share/applications/com.microsoft.VSCode.desktop`
    and `~/.local/share/applications/com.microsoft.VSCode.UrlHandler.desktop`.

### This repository

- [ ] **Finish testing interview mode** (`scripts/interview-mode`; README, section "Interview mode")
  - Tested on 2026-12-03: the Stream Deck key, Chrome tabs, a Meet call, Zoom and a Claude Code sound.
  - With the key on `ON`, a message in Slack, Telegram and Discord must make no sound and show no banner. Check that each message arrived.
  - If an app does make a sound, run `pactl -f json list sink-inputs` while it plays and add its name to `MUTED_STREAMS`.
- [ ] **Chain more hook types** (`hooks/`, `scripts/run-local-git-hook.sh`)
  - Repositories with their own `prepare-commit-msg` in `.git/hooks` stop running it under the global `core.hooksPath`.
  - Add a hook file and a script for it, following the pattern of the other five hooks.
  - `commit-msg` chains since 2026-12-16.
- [ ] **Check that the Claude Code settings symlink survives a settings change** (the file is in the private repository)
  - After the next "always allow" answer or `/config` change, run `readlink ~/.claude/settings.json`.
  - Empty output means Claude Code replaced the link with a regular file.
    Then move the new content back into the repository and restore the link.

### GitHub repositories

- [ ] **Test `my-nvc-app` 2.0.0 (Expo SDK 58) on a phone**
  - CI, bundles and Docker pass, but nobody has run SDK 58 on a device. Check the EAS build result on expo.dev.
- [ ] **Remove a stale table of contents from a project skill**
  - The repository and its workflow are in the private to-do file.

### Personal

- [ ] **Work through the dated personal item in the private to-do file** (due 2026-11-09) (`~/workspace/dotfiles-private/TODO.md`)
- [ ] **Decide on per-component Vitest tests for the course demo app**
  - Proposal: one test file next to each layout component and page, rendering it directly instead of through a route.
  - Waiting for the user's yes or no.

### Blog

Blog tasks live in `TODO.md` in the blog's repository.

## Done

- [x] **Buy and test the 2 TB external SSD** (`linux/external-ssd.md`). 2026-12-30.
  - Results are in that file. Formatting is a separate open task.
- [x] **Find the cause of Chrome freezes where the mouse moves but clicks do nothing**. 2026-12-25.
  - Other windows keep responding during a freeze.
  - 2026-12-15: a 2-hour CPU log showed the Chrome browser process above one core for up to 10 s while pages load.
  - 2026-12-16: during a freeze the browser process was idle, and gnome-shell logged
    `Buggy client caused popup to be placed outside of parent window`.
    Hypothesis: a hidden Wayland popup holds the input grab.
  - 2026-12-21: no `Buggy client` line, one tab process at 95 % CPU for 3 minutes, then the freeze cleared on its own.
    The "idle" readings came from `ps`, which averages CPU over the life of the process, so they prove nothing.
  - Evidence now comes from `chrome-freeze` (see README, "Chrome freezes"): a recorder service and a snapshot.
  - 2026-12-22, from the recorder: from about 10:48 to 10:52, the browser process stayed at 90–149 % CPU,
    with the GPU process near 0 % and 1 to 6 tabs above 20 % (one at up to 517 %).
    The snapshot key failed on a bug, since fixed, so which browser thread was busy remains unknown.
  - 2026-12-24, three snapshots during a freeze: the main thread of the browser process ran at 103–106 % CPU
    from 11:28:17 to 11:28:53, with the GPU process near 0 %. An input grab does not explain this freeze.
  - The recorder shows the same pattern since 2026-12-22, almost always 6 h 05 min apart, also at night:
    a new tab process gets busy, and about 1 minute later the main thread stays above 100 % for 20 to 45 s.
    The freeze predicted for 2026-12-24 17:33 came on time.
  - Main suspect: the Google Docs Offline extension. It has a 5-minute alarm that is due seconds before each run since the night of 2026-12-22,
    and the local Google Docs database was rewritten during the 17:32 run.
    Not proven: which page the tab process loads, and what the main thread computes.
  - Tampermonkey gets busy when each freeze starts. It may make the freezes longer, but its alarms do not fit the interval.
  - Test: Docs Offline is off since 2026-12-24 at about 17:42, with no other change.
  - Result: no freeze at 23:38 on 2026-12-24 or 05:43 on 2026-12-25, and no gap in the recorder log.
    The background job of Google Docs Offline triggered the 6-hour freezes. Fix: keep Docs Offline off.
  - Unknown: why the job blocks the main thread, and whether it caused the freezes of 2026-12-15 and 2026-12-16.
  - If a freeze comes back: press the Stream Deck snapshot key while it lasts, and reopen this task.
- [x] **Follow the SkillSpector pull request until it is merged** (<https://github.com/NVIDIA/SkillSpector/pull/1268>). Closed 2026-12-21.
  - An upstream fix (#1411) removed the false positive, so I closed the pull request as superseded.
- [x] **Skip host dependency installs in a repository that uses a sandbox container** (`scripts/install-dependencies-on-change.sh`). 2026-12-09.
  - The script does nothing when the repository or worktree has `.devcontainer/run`.
  - Tests in `tests/test_install_dependencies_on_change.py`.
- [x] **Fix the pre-push hook on large pushes** (`scripts/detect-push-without-tests.sh`). Discarded 2026-12-09.
  - The user does not make pushes large enough to reach the 128 KiB limit.
- [x] **Remove the dead `config/claude/*` exclusion** (`scripts/generate-markdown-toc.sh`). 2026-12-09.
  - The `.agents/skills` exclusion stays.
- [x] **Archive 86 more repositories** chosen by the user from the 96 with no commit in 12 months. 2026-11-15.
  - The user keeps the other 10 active.
- [x] **Upgrade `my-nvc-app` to Expo SDK 58**. 2026-11-15, `f206faa`.
  - React 19.3, React Native 0.88, Node 22 in CI, EAS workflows and Docker. App version 2.0.0.
- [x] **Archive 57 repositories**. 2026-11-15.
  - Forks older than 60 days, private interview exercises, and three old katas and projects.
- [x] **Copy existing skills into `ai-office`**: only `ship` moved, by the user's choice. 2026-11-15, `11aaf54`.
  - `review-acceptance-criteria` stays in its own project: it is not generic.
- [x] **Stop Snyk**. 2026-11-15.
  - Snyk no longer opens pull requests. The active repositories no longer have its webhooks.
- [x] **Fix the failing CI of `my-nvc-app`**: aligned packages with Expo SDK 51. 2026-11-15, `096a406`.
- [x] **Close the stale Snyk and Dependabot pull requests**. 2026-11-15.
  - `katas`: 20 closed and their branches deleted. The user archived `payments-api` instead, so its 105 PRs stay frozen.
- [x] **Automate dependency updates** in `my-nvc-app`, `python-kata-template`, `typescript-kata-template` and `java-kata-template`. 2026-11-15.
  - Grouped minor and patch updates, a cooldown, auto-merge with `GITHUB_TOKEN` once the required check passes,
    and a `main: require CI` ruleset that repository admins bypass.
  - `typescript-kata-template`: removed the npm `node` package (`3b96db7`), which broke `make deps` in the pre-commit hook.
- [x] **Choose a license for `ai-office`**: MIT. 2026-11-15, `a555bf2`.
- [x] **Add a third Claude Code sound for idle notifications**. 2026-11-11.
  - `idle_prompt` plays Mixkit "Magic notification ring" (2344). `permission_prompt|elicitation_dialog` keeps the "need attention" sound.
  - The install script downloads it from Mixkit when missing.
- [x] **Finish the TV remote script** (the script is in the private repository, `tv/tv`). 2026-11-07.
  - Dropped input switching: the TV ignores the HDMI keys and has nothing connected.
- [x] **Keep Claude Code sessions and export them to Markdown**. 2026-11-05.
  - `cleanupPeriodDays` is 3650 in the Claude Code settings.
  - A `SessionEnd` hook runs `scripts/claude-session-export`. The output folder is in the private to-do file.
- [x] **Install the gcloud and Atlassian (`acli`) CLIs and upgrade uv**. 2026-11-05.
  - Projects that use these CLIs track their own work in their own repositories.
  - gcloud lives in `~/.local/share/google-cloud-sdk`, linked from `~/.local/bin`. `acli` is in `~/.local/bin`. pipx manages uv.
- [x] **Run `scripts/setup-yubikey-pam.sh setup` and `enroll` for real**. 2026-11-05.
  - `setup` on the configured machine made a backup, kept the credential and left one rule per PAM file. `doctor` found no problems.
  - `enroll` replaced the credential. `pamu2fcfg` asked for the key's FIDO2 PIN before the touch; the new credential still needs only a touch.
  - `sudo -v` and `pkexec /usr/bin/true` both worked with a touch.
- [x] **Turn off OTP mode on the YubiKey**. 2026-11-05.
  - Ran `ykman config usb --disable OTP` and `ykman config nfc --disable OTP`. A touch no longer types a code.
  - Slot 1 still holds the factory credential. `ykman config usb --enable OTP` brings it back if a service needs Yubico OTP.
- [x] **Kernel cleanup**. 2026-11-05.
  - Rebooted into 7.0.0-42. `ollama list` shows its 8 models, so the `/etc/fstab` bind mount works at boot.
  - Purged the `rc` packages of 7.0.0-34 (image, modules, ZFS modules) and `/lib/modules/7.0.0-34-generic`.
  - 7.0.0-38 stays installed as the fallback kernel.
- [x] **Prune the Déjà Dup repository**. 2026-11-01.
  - Removed 28.7 GiB left by the failed runs; 155 GiB remain.
    `restic check` found no errors.
- [x] **First cloud backup (Déjà Dup)**. 2026-11-01.
  - Snapshot saved at 14:12 after 50 minutes; about 71 GiB uploaded.
    Earlier runs had failed with HTTP 500 or had stopped partway.
- [x] **Move the program folders on the data disk**. 2026-11-01.
  - `ollama-models`: moved, `/etc/fstab` bind mount updated.
  - `jetbrains-apps`: moved with Toolbox closed; paths rewritten in Toolbox state, channels, scripts and app launchers.
  - `docker-desktop`: deleted, a leftover of an uninstalled Docker Desktop.
  - Toolbox shell scripts on PATH for the desktop session (`config/environment.d/999-jetbrains-toolbox.conf`).
    Named `999-*` because `/etc/environment` resets PATH in `99-environment.conf`.
- [x] **Small clean-ups after the reorganization**. 2026-11-01.
  - Moved personal files off the system partition.
  - Deleted the 37 `.bak-reorg`, `.bak-reorg-1` and `.bak-carpetas` config backups.
  - OBS `Audio_calls` simple-mode recording path now points to an existing folder.
  - Removed the expired `kernel-cleanup-reminder` user timer and its unit files.
  - Deleted Homebrew's GNOME settings keyfile.
    Always use `/usr/bin/gsettings` or `dconf`: Homebrew's `gsettings` writes a file GNOME ignores.
- [x] **Reorganize the data disk**. 2026-10-31.
  - Updated app configs, Files bookmarks, Chrome bookmarks and Déjà Dup paths.
- [x] **Password-protect sensitive folders with gocryptfs** (`scripts/encrypted-folders`).
  Commit `a13813d`. 2026-11-01.
  - `status` and `unlock` flag files saved into a locked folder.
    The folder list is in `~/.config/encrypted-folders/folders`, outside this repository.
- [x] **Version the global Claude Code instructions** (`config/claude/`).
  Commit `9401a81`. 2026-11-01.
- [x] **Shrink course videos over 500 MB to HEVC** (83 GB to 50 GB). 2026-11-01.
- [x] **Ignore virtualenvs and other language folders globally** (`home/.gitignore_global`).
  Commit `a355a38`.
  - Added Python entries (`.venv/`, `venv/`, `__pycache__/`, `*.py[cod]`, tool caches) and Elixir entries (`.elixir_ls/`, `/_build/`, `/deps/`).
  - `/_build/` and `/deps/` match only at a repository root, so a `deps/` folder deeper in another project is not hidden.
- [x] **`cat` output too dark on a black terminal** (`home/.zshrc`).
  Commit `70b5d39`.
  - The old alias picked the light `GitHub` theme because GNOME `color-scheme` is `'default'` on this machine.
  - The alias is now `bat --theme=auto`. bat 0.25 reads the terminal background and uses `BAT_THEME_DARK` (`Monokai Extended`) or `BAT_THEME_LIGHT` (`GitHub`).
- [x] **tdd-guard leftovers** (`~/.claude/settings.json`, npm, Homebrew).
  Commit `774ae4e`.
  - Removed the deny rule `Read(.claude/tdd-guard/**)`.
    No repository under `~/workspace` has a `.claude/tdd-guard/` folder.
  - Uninstalled the npm copy and the Homebrew copy (1.1.0).
  - Removed `tdd-guard` from `langs/js/global_modules.txt`.
- [x] **`apps/` and the "no tests" check** (`scripts/detect-files-without-tests.sh`).
  Commit `c30fc0b`.
  - The check reads an optional `.no-tests-ignore` at the repository root: one extended regex per line.
    It leaves out matching paths before it looks for tests.
  - This repository's `.no-tests-ignore` contains `^apps/`.
    Other repositories have no such file and keep the full check.
- [x] **Security assessment of this repository**. 2026-11-01.
  - No live credentials found in the tree or history.
  - Removed the old IDE export and other work references; enabled GitHub secret scanning and push protection.
  - Rewrote the history to remove the same references and recreated the GitHub repository.
  - Added a gitleaks scan of staged changes to the pre-commit hook (`scripts/detect-secrets.sh`).
