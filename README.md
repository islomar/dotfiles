<!-- START doctoc generated TOC please keep comment here to allow auto update -->
<!-- DON'T EDIT THIS SECTION, INSTEAD RE-RUN doctoc TO UPDATE -->
**Table of Contents** *generated with [DocToc](https://github.com/thlorenz/doctoc)*

- [dotfiles](#dotfiles)
  - [OS setups](#os-setups)
  - [Git hooks](#git-hooks)
    - [Setup](#setup)
    - [Turn the hooks off in one repository](#turn-the-hooks-off-in-one-repository)
    - [Hooks](#hooks)
    - [Repository hooks](#repository-hooks)
    - [Requirements](#requirements)
    - [Skip the hooks](#skip-the-hooks)
  - [Interesting tools](#interesting-tools)
    - [OSX](#osx)
    - [Linux](#linux)
  - [IntelliJ settings](#intellij-settings)
  - [Android: Tasker step automation](#android-tasker-step-automation)
  - [Phone photo sync](#phone-photo-sync)
  - [Backup to the external SSD](#backup-to-the-external-ssd)
  - [Off-site backup](#off-site-backup)
  - [Backup of documents to the cloud](#backup-of-documents-to-the-cloud)
  - [YubiKey](#yubikey)
  - [Claude Desktop: MarkItDown MCP server](#claude-desktop-markitdown-mcp-server)
  - [How to set up my Stream Deck Mini](#how-to-set-up-my-stream-deck-mini)
    - [Interview mode](#interview-mode)
    - [ydotool](#ydotool)
  - [Wacom tablet](#wacom-tablet)
    - [Installation](#installation)
    - [Software](#software)
    - [OpenBoard installation](#openboard-installation)
  - [UPS](#ups)
    - [Desktop notifications](#desktop-notifications)
    - [Shutdown on low battery](#shutdown-on-low-battery)
  - [Webcam](#webcam)
  - [Chrome freezes](#chrome-freezes)

<!-- END doctoc generated TOC please keep comment here to allow auto update -->

# dotfiles

All general purpose dot files with preferences and settings.

`git clone git@github.com:islomar/dotfiles.git ~/.dotfiles`

Some references used:

- [CodelyTV](https://github.com/CodelyTV/dotfiles)
- <https://dotfiles.github.io/>
- <https://github.com/marianudo/dotfiles>
- <https://github.com/google/styleguide/blob/gh-pages/intellij-java-google-style.xml>

## OS setups

- [Ubuntu](./install_ubuntu_apps.sh)
  - scripts/install-home-files.sh
- [OSX](./install_osx_apps.sh)
- Common:
  - [Install scripts](./install_scripts.sh)

## Git hooks

The hooks in [`hooks/`](./hooks) run in every repository on the machine, or only in the repositories you choose.

### Setup

Both options set `core.hooksPath`. A repository's local value overrides the global one.

| Option | Script | Where the setting goes |
|---|---|---|
| Every repository | [`scripts/configure-global-git-hooks.sh`](./scripts/configure-global-git-hooks.sh) | Global Git config: `core.hooksPath = ~/.dotfiles/hooks` |
| One repository | [`scripts/configure-local-git-hooks.sh [repository-path]`](./scripts/configure-local-git-hooks.sh) | That repository's `.git/config` |

`~/.gitconfig` links to `home/.gitconfig`, which already contains the global setting.
A machine that links `home/.gitconfig` gets the hooks in every repository.
To use only the local option, remove `hooksPath` from `home/.gitconfig` on that machine.

`configure-local-git-hooks.sh` uses the current directory if you pass no path.
It does not replace an existing local `core.hooksPath`, such as one set by Husky,
because that turns off the other tool's hooks.
It prints the command to replace it anyway.
To undo it, run `git config --unset core.hooksPath` in the repository.

A repository with its own local `core.hooksPath` ignores the global hooks.

### Turn the hooks off in one repository

With the global option, run this in the repository:

```bash
git config core.hooksPath .git/hooks
```

Git then runs only the repository's own hooks from `.git/hooks`.
To turn the global hooks back on, run `git config --unset core.hooksPath`.

### Hooks

Each file in `hooks/` only calls the script with its name in `scripts/`, passing on its arguments and stdin.
The script holds all the logic.

| Hook | Git runs it | Script | What the script runs | Can block |
|---|---|---|---|---|
| `pre-commit` | Before a commit | [`pre-commit.sh`](./scripts/pre-commit.sh) | The checks below | Yes |
| `commit-msg` | After you write the commit message | [`commit-msg.sh`](./scripts/commit-msg.sh) | [`detect-commit-without-tests.sh`](./scripts/detect-commit-without-tests.sh) | Yes |
| `pre-push` | Before a push | [`pre-push.sh`](./scripts/pre-push.sh) | [`detect-push-without-tests.sh`](./scripts/detect-push-without-tests.sh) | Yes |
| `post-merge` | After a merge or a fast-forward pull | [`post-merge.sh`](./scripts/post-merge.sh) | [`install-dependencies-on-change.sh`](./scripts/install-dependencies-on-change.sh) | No |
| `post-rewrite` | After a rebase or `commit --amend` | [`post-rewrite.sh`](./scripts/post-rewrite.sh) | `install-dependencies-on-change.sh`, on rebase only | No |

`scripts/pre-commit.sh` runs three checks:

1. [`detect-secrets.sh`](./scripts/detect-secrets.sh) rejects a commit when [gitleaks](https://github.com/gitleaks/gitleaks)
   finds a secret in the staged changes. It only warns when gitleaks is not installed.
2. [`generate-markdown-toc.sh`](./scripts/generate-markdown-toc.sh) updates the doctoc table of contents
   in staged Markdown files and stages the result. It decodes percent-encoded anchors (`#d%C3%ADa` to `#día`),
   because rumdl only accepts the decoded form.
3. [`check-markdown.sh --staged`](./scripts/check-markdown.sh) runs rumdl and Vale on staged Markdown files.
   rumdl fixes what it can and stages the fixes. Vale only reports: it blocks the commit only when it cannot run.
   Vale uses the repository's `.vale.ini` if present, otherwise [`config/vale/.vale.ini`](./config/vale/.vale.ini).
   Vale skips `claude-sessions/`, which holds verbatim session exports.

Checks 2 and 3 change files, so they run only in my own repositories.
[`is-own-repository.sh`](./scripts/is-own-repository.sh) decides: a repository is someone else's when its `origin`
or `upstream` remote belongs to an account that is not in its `OWN_ACCOUNTS` list.
To override it in one repository, run `git config dotfiles.ownRepository true` (or `false`) there.

`scripts/commit-msg.sh` runs [`detect-commit-without-tests.sh`](./scripts/detect-commit-without-tests.sh),
which rejects a commit that changes JS/TS or Elixir source files without a test file.
It lets a commit through when its subject starts with `refactor:` or `refactor(scope):`, because a refactoring changes no behaviour.
It runs in `commit-msg` because `pre-commit` cannot see the message.
`pre-push` runs the same check on the pushed commits, with no exception for refactorings.
A repository can leave paths out of both checks with a `.no-tests-ignore` file at its root: one extended regex per line,
matched against paths relative to the root. The check skips blank lines and lines that start with `#`.
This repository's [`.no-tests-ignore`](./.no-tests-ignore) leaves out `^apps/`.

`install-dependencies-on-change.sh` compares the commit before the pull with `HEAD`
and runs one command per changed dependency file:

| Changed file | Command |
|---|---|
| `pyproject.toml`, `uv.lock`, in a folder with a `uv.lock` | `uv sync --locked`, in that folder |
| `pyproject.toml`, `poetry.lock`, in a folder without a `uv.lock` | `make build`, in the nearest folder at or above the changed file whose `Makefile` has a `build` target; skipped if there is none |
| `package.json`, `package-lock.json`, `yarn.lock` | In the folder of the changed file: `yarn install` if `yarn.lock` exists, otherwise `npm install`; then `npm run build --if-present` |
| `mix.exs`, `mix.lock` | `mix deps.get && mix compile` |
| `.tool-versions` | `asdf install`, then the Elixir setup steps in `scripts/install-dependencies-on-change.sh` |

These commands come from the repository you pull.
A pull in an untrusted repository runs that repository's build and install scripts.

With `pull.rebase = true`, a pull without local commits runs `post-merge`.
A pull with local commits rebases them and runs `post-rewrite` instead.
Both run the same dependency check.

### Repository hooks

Git skips `.git/hooks` when `core.hooksPath` has a value.
Each hook script calls [`scripts/run-local-git-hook.sh`](./scripts/run-local-git-hook.sh) at the end,
which runs the repository's own hook of the same name, if present.
This covers `pre-commit`, `commit-msg`, `pre-push`, `post-merge` and `post-rewrite` only.
Other hooks in `.git/hooks`, such as `prepare-commit-msg`, do not run.

### Requirements

- Secret scan: [gitleaks](https://github.com/gitleaks/gitleaks).
- Markdown checks: [rumdl](https://github.com/rvben/rumdl), [Vale](https://vale.sh/) and
  [doctoc](https://www.npmjs.com/package/doctoc) (`npm install --global doctoc`).
  Download the Vale styles once with `vale sync --config ~/.dotfiles/config/vale/.vale.ini`.
  Spell checking accepts English and Spanish. The Spanish dictionary lives in
  [`config/vale/styles/config/dictionaries`](./config/vale/styles/config/dictionaries), so it needs no extra install.
  It comes from the LibreOffice dictionaries (Debian package `hunspell-es`), tri-licensed under GPL, LGPL and MPL.
- Dependency check: the tools of each project, such as `make`, `npm`, `yarn`, `mix` and `asdf`.

### Skip the hooks

- One commit or push: `git commit --no-verify`, `git push --no-verify`.
- One pull: `git -c core.hooksPath=/dev/null pull`.

## Interesting tools

### OSX

- <https://github.com/chipsenkbeil/choose>
- <https://www.macbartender.com/>
- <https://bjango.com/mac/istatmenus/>
- <https://apps.apple.com/us/app/dato/id1470584107?mt=12>
- Tiling manager: <https://github.com/koekeishiya/yabai>

### Linux

- <https://github.com/davatorium/rofi>
- Tiling manager: <https://i3wm.org/>
- <https://dwm.suckless.org/>

## IntelliJ settings

- I'm using the "IDE Settings Sync" plugin, which syncs the IDE settings on every instance where I'm logged in.
- Still, the exported settings are included in this repo as a ZIP file

## Android: Tasker step automation

Tasker writes 25,000 steps per day into Health Connect.
Setup for a new phone, the ADB helper script and the Tasker backup are in [`apps/tasker`](./apps/tasker/README.md).

## Phone photo sync

KDE Connect, Syncthing and a daily backup between the Fairphone 6 and this PC.
Summary, setup script and phone steps are in [`apps/phone-sync`](./apps/phone-sync/README.md).

## Backup to the external SSD

[`scripts/ssd-backup`](./scripts/ssd-backup) saves an encrypted [restic](https://restic.net/) snapshot of the home folder and the data disk.
It includes the phone files that Syncthing copies to the PC.

| Command | What it does |
|---|---|
| `make ssd-backup-install` | Installs the daily timer (13:00, or at the next login) |
| `make ssd-backup` | Backs up now |
| `make ssd-backup-status` | Lists the snapshots |
| `journalctl --user -u ssd-backup` | Shows the log |

- It keeps 7 daily, 4 weekly and 12 monthly snapshots, and checks the repository once a week.
- A notification appears when a backup or check fails, after 3 days without the drive, and after 3 days without contact with the phone.
- The daily run waits up to 5 minutes for the drive.
- Folders, excluded paths and the drive path are in `~/.config/ssd-backup`, a link to `~/workspace/dotfiles-private/ssd-backup`.
- The password is in 1Password and in the GNOME keyring. Without it, nobody can read the backup.
- Eject the drive before unplugging it: exFAT has no journal.
- Not covered: `/etc`, Docker data and anything else that only root can read.

To restore one folder into a new place:

```bash
source ~/.config/ssd-backup/config
RESTIC_PASSWORD_COMMAND="$PASSWORD_COMMAND" restic -r "$REPOSITORY" restore "latest:$HOME/Documents" --target ~/restored
```

On another computer, install restic, pass the repository folder on the drive with `-r`, and type the password from 1Password.

## Off-site backup

A second, encrypted copy of the [SSD backup](#backup-to-the-external-ssd) folders, on a disk that stays away from the laptop.
It uses [`scripts/ssd-backup`](./scripts/ssd-backup) with its own config, the same excluded paths and the same password. It has no timer.

| Command | What it does |
|---|---|
| `make offsite-backup-init` | Creates the repository, once per disk |
| `make offsite-backup` | Backs up, removes old snapshots and checks the repository |
| `make offsite-backup-status` | Lists the snapshots |

To update the copy:

1. Plug in the disk. The desktop mounts it at `/run/media/$USER/Offsite`; if it does not, open it in Files.
2. Run `make offsite-backup` and wait until it finishes. Keep the laptop plugged in and awake.
3. Eject the disk in Files before unplugging it.

- Retention is the same as for the SSD. The check runs if the last one is 7 or more days old.
- Messages and notifications from the script say "SSD". They refer to this disk during an off-site run.
- Config is in `~/.config/offsite-backup`.

To restore one folder into a new place:

```bash
source ~/.config/offsite-backup/config
RESTIC_PASSWORD_COMMAND="$PASSWORD_COMMAND" restic -r "$REPOSITORY" restore "latest:$HOME/Documents" --target ~/restored
```

## Backup of documents to the cloud

[`scripts/cloud-backup`](./scripts/cloud-backup) keeps a small encrypted restic copy of the documents in Google Drive, in case the laptop and the SSD are lost together.
It leaves out pictures, videos, sound, compressed archives, programs and encrypted folders. The SSD backup holds those.
Pictures inside PDF or Office files do go in.

| Command | What it does |
|---|---|
| `make cloud-backup-install` | Installs the daily timer (14:00, or at the next login) |
| `make cloud-backup` | Backs up now |
| `make cloud-backup-list` | Shows the size of each folder, without uploading |
| `make cloud-backup-status` | Lists the snapshots |
| `scripts/cloud-backup login` | Connects to Google Drive on a new computer |

- It keeps 7 daily and 3 monthly snapshots, and checks the repository once a week.
- A notification appears when a backup or check fails, or when the laptop is offline and the last backup is 3 or more days old.
- The daily run waits up to 5 minutes for the network.
- Folders and extra exclusions are in `~/.config/cloud-backup`, a link to `~/workspace/dotfiles-private/cloud-backup`.
- The Google login needs its own OAuth client. Create it at <https://console.cloud.google.com/auth/overview/personal>, type Desktop app, and enable the Google Drive API in that project.
  Personal mode needs no website, no verification and no publishing. The normal External type does.
- The login only sees files that it creates. To restore, use the same client ID and secret, stored in 1Password.
- The backup password is the same as for the SSD backup.

## YubiKey

A touch on the key replaces the password in `sudo` and in polkit pop-ups.
The password stays as a fallback.
Login and the lock screen keep the password, because a login without it leaves the GNOME keyring locked.

Plug in the key, then run [`scripts/setup-yubikey-pam.sh`](./scripts/setup-yubikey-pam.sh):

| Command | What it does |
|---|---|
| `setup` | Installs the packages, creates a credential if needed, and configures PAM and polkit. Safe to re-run. |
| `enroll` | Replaces your credential. Run it after a hostname change, because the credential is tied to the hostname. |
| `doctor` | Shows the state of every part and changes nothing. |

The script keeps the credential in `/etc/Yubico/u2f_keys`, which only root can change.
Each machine creates its own credential, so this repository holds no key data.

Limits:

- A touch does not unlock the GNOME keyring, `gocryptfs` folders or apps with their own password.
- If the key has a FIDO2 PIN, `setup` and `enroll` ask for it before the touch. `sudo` and pop-ups still ask for a touch only.
- With Yubico OTP on, a touch with no FIDO prompt active types a code into the focused window and presses Enter.
  Turn it off with `ykman config usb --disable OTP` and `ykman config nfc --disable OTP`.
- With the key plugged in, `sudo` and pop-ups wait for a touch before they offer the password.
- Polkit 127 and later need a sandbox exception, in `/etc/systemd/system/polkit-agent-helper@.service.d/u2f.conf`.
- Do not add pam_u2f's `debug` option to `/etc/pam.d/polkit-1`. It put the polkit helper in a restart loop.

To undo the setup, restore the files from the newest folder in `/var/backups/yubikey-pam`, delete the sandbox exception, and run `sudo systemctl daemon-reload`.

## Claude Desktop: MarkItDown MCP server

[MarkItDown](https://github.com/microsoft/markitdown/tree/main/packages/markitdown-mcp) converts Word, PowerPoint, Excel, PDF, EPUB, HTML and ZIP files to Markdown.
Claude Desktop has no shell, so this server is its only way to read those formats.
Claude Code does not need it: it runs `uvx markitdown <file>` when needed.

The server runs in Docker with `~/Downloads` mounted read-only and no network.
The server has no authentication and can read any file its user can read, so the container limits what it sees.

Build the image, as your user so it can read files with mode 600:

```bash
git clone --depth 1 https://github.com/microsoft/markitdown.git
cd markitdown/packages/markitdown-mcp
docker build --build-arg USERID="$(id -u)" --build-arg GROUPID="$(id -g)" -t markitdown-mcp:latest .
```

Add the server to `~/.config/Claude/claude_desktop_config.json` under `mcpServers`, then restart Claude Desktop:

```json
"markitdown": {
  "command": "docker",
  "args": ["run", "--rm", "-i", "--network", "none",
           "-v", "/home/<user>/Downloads:/workdir:ro",
           "markitdown-mcp:latest"]
}
```

Usage and limits:

- Refer to files by their path in the container: `~/Downloads/report.docx` is `file:///workdir/report.docx`.
- Web addresses fail on purpose. Use the `fetch` server for web pages.
- No OCR for scanned PDFs or images. That needs Azure or an LLM plugin.
- No automatic updates. To update, clone again and rebuild the image.

## How to set up my Stream Deck Mini

- [elgato Stream Deck Mini](https://www.elgato.com/us/en/p/stream-deck-mini)
- <https://help.elgato.com/hc/en-us/articles/360028232451-Elgato-Stream-Deck-Plugins>
- App: [StreamController](https://streamcontroller.github.io/docs/latest/), installed with Flatpak
- Run `install_elgato_stream_deck.sh`. It installs StreamController, adds the udev rule for the
  device and restores the pages from `apps/streamcontroller/` if StreamController has none.
- On GNOME, the script also sets up automatic page switching by window: it sets
  `XDG_CURRENT_DESKTOP=GNOME` for the Flatpak and requests the StreamController GNOME extension.
  Approve the GNOME dialog, then restart StreamController.
- In StreamController, open the menu > Open Store and install what the pages use:
  - Plugins: OS, Deck, OBS, Clocks, Weather, Battery, Speedtest and Pomodoro Timer.
  - Icon packs: Material Icons and Bootstrap Icons. The pages refer to these icons, and
    `export_apps.sh` does not export them.
- In Settings > Plugins > OBS, enter the OBS WebSocket password.
- The Pomodoro Timer plugin only blinks the key when a timer ends.
  `apps/streamcontroller/patches/pomodoro-finish-sound.patch` makes it also play a sound once.
  `install-home-files.sh` downloads the sound into the private repository.
  After installing or updating the plugin from the Store, run `install_elgato_stream_deck.sh` again
  to apply the patch, then restart StreamController.
- The OBS buttons run `obs-ctl` (`scripts/obs-ctl`), linked into `~/.local/bin` by `install-home-files.sh`.
- The Refocus key on Page 4 runs `scripts/refocus-webcam`. See [Webcam](#webcam).
- The lock key on Page 4 runs `scripts/encrypted-folders`.
  One action shows the state every 5 seconds (`deck`). The other runs `toggle` on a press.
  A press locks every folder if any is unlocked. Otherwise it unlocks them all, with 1Password approval.
  If an app still holds a folder open, a press detaches it: nothing new can open it, and it stays
  locked on later presses until that app exits.
  The notification and `encrypted-folders status` name that app and its PID.
  The usual culprit is a GNOME image loader (`glycin-*`) left over from a thumbnail; `kill <pid>` frees the folder.
- The bell key on Page 4 runs `scripts/interview-mode`. See [Interview mode](#interview-mode).
- `export_apps.sh` exports the current pages to `apps/streamcontroller/`.
- StreamController adds its own autostart entry.
- Focus the browser tab that plays sound: [`apps/focus-audible-tab-extension`](./apps/focus-audible-tab-extension/README.md).
  An OS plugin **Hotkey** action sends `Alt+Shift+M`. The browser must have focus.
- Google Meet controls: [streamdeck-googlemeet](https://github.com/ChrisRegado/streamdeck-googlemeet).
  - Version 1.6.3. The [release page](https://github.com/ChrisRegado/streamdeck-googlemeet/releases/tag/v1.6.3)
    has the Chrome extension, the Firefox extension and the Stream Deck plugin.
  - The browser extension connects to the plugin on `ws://127.0.0.1:2394`.
  - The plugin runs in [OpenDeck](https://github.com/nekename/OpenDeck), which runs Elgato Stream Deck plugins on Linux.
    OpenDeck installs it as `~/.config/opendeck/plugins/com.chrisregado.googlemeet.sdPlugin`.
  - Chrome loads the extension unpacked from [`apps/chrome-extension-v1.6.3`](./apps/chrome-extension-v1.6.3).
    Do not move or delete this folder. Chrome does not keep its own copy.
  - Firefox installs the extension from the `.xpi` file and keeps its own copy in the profile.
- Icons:
  - <https://www.flaticon.com/authors/anggara/color-lineal-color?author_id=1427&type=standard>
  - <https://www.dropbox.com/s/a1zt9q4tv47sam4/72.zip?dl=0>

### Interview mode

[`interview-mode`](./scripts/interview-mode) silences the laptop before an interview. A press on the bell key turns it on or off.
It stays on until the next press, also after a restart.

| Part | What happens |
|---|---|
| GNOME | Do Not Disturb is on. Event sounds are off. |
| Slack, Telegram, Discord, Firefox, Claude Code sounds | Muted, also for sounds that start later. |
| Chrome | Every tab is muted except Meet, Teams and Zoom. |

Turning it off puts back the previous state: what was already muted stays muted.

- The key shows `OFF`, `ON`, `WAIT` during a change, or `CHECK` when a part failed. `interview-mode status` names that part.
- The bell is crossed out only when the key shows `ON`. The key passes its page and position to the script:
  if you move it, change `Page_4 1,1` in its command.
- Critical notifications still appear, because GNOME shows them during Do Not Disturb. The UPS alerts are critical.
- To hear a muted Chrome tab, click the Interview Mode icon in the toolbar while that tab is open.
- Do not take a call in Firefox, Slack, Discord or Telegram with this mode on: they are muted.
- Chrome does not run the extension in Incognito windows unless you allow it in the extension details.
- Not covered: the phone, the Slack status and the unread badges on the dock.

Chrome plays all tabs from one process, so only an extension can mute one tab.
To install it, run `install-home-files.sh`, open `chrome://extensions`, turn on **Developer mode**,
click **Load unpacked** and select [`apps/interview-mode-extension`](./apps/interview-mode-extension).
Do not move or delete that folder. Chrome starts `interview-mode` itself and talks to it through
[native messaging](https://developer.chrome.com/docs/extensions/develop/concepts/native-messaging), with no network port.

`make test` runs the tests of the script and the extension.

### ydotool

- `xdotool` does not work from Ubuntu 22.04 (because of the migration from Xorg to Wayland)
- Some alternatives: `dotool` and `ydotool`
  - <https://github.com/ReimuNotMoe/ydotool>
  - <https://gabrielstaples.com/ydotool-tutorial/#gsc.tab=0>
  - <https://github.com/torvalds/linux/blob/master/include/uapi/linux/input-event-codes.h>  

## Wacom tablet

- Model: [One by Wacom, model CTL-672](https://estore.wacom.com/en-de/one-by-wacom-medium-s-ctl-672-s.html)
  - <https://www.wacom.com/en-us/getting-started/one-by-wacom>
- Unpack One by Wacom: <https://www.youtube.com/watch?v=GRjwkf0Qbg4>
- <https://www.wacom.com/en-es/about-wacom/news-and-events/2020/1436>

### Installation

- <https://linuxwacom.github.io/>
- <https://help.ubuntu.com/stable/ubuntu-help/wacom.html.en>
- <https://github.com/linuxwacom>

### Software

- OpenBoard: <https://www.youtube.com/watch?v=4znZqySzUoQ>
- Limnu
- Pear Deck
- Kami (web)
- Collaboard (web)
- Explain everything (web)

### OpenBoard installation

- `sudo apt install onboard`
- `sudo apt --fix-broken install`
- <https://github.com/OpenBoard-org/OpenBoard/releases/download/v1.6.1/openboard_ubuntu_20.04_1.6.1_amd64.deb>
- `sudo dpkg -i openboard_ubuntu_20.04_1.6.1_amd64.deb`

## UPS

An Eaton 3S 550 UPS powers the laptop and talks to it over USB.
[Network UPS Tools](https://networkupstools.org/) (NUT) reads it under the name `eaton`.

| Command | What it does |
|---|---|
| [`show-ups-office-info`](./scripts/show-ups-office-info) | Shows the state of `eaton@localhost`: power source, battery charge and runtime, load, output voltage, outlets and beeper. |
| `show-ups-office-info <ups>@<host>` | Shows the state of another UPS. |
| [`monitor-ups-office`](./scripts/monitor-ups-office) | Prints status, charge, runtime and load every 2 seconds until Ctrl+C. Marks each switch to battery and back. Run it when the UPS loses mains power. |
| `monitor-ups-office <seconds> [<ups>@<host>]` | Same, with another interval or UPS. |
| [`mute-ups-office-alarm`](./scripts/mute-ups-office-alarm) | Silences the alarm that is sounding now (`beeper.mute`). |
| [`unmute-ups-office-alarm`](./scripts/unmute-ups-office-alarm) | Turns the beeper back on (`beeper.enable`). A link to `mute-ups-office-alarm`. |

The scripts need `upsc` and `upscmd`, from the `nut-client` package.
Mute only silences an alarm that is sounding: with no alarm, the beeper stays `enabled`.

The mute and unmute scripts log in to NUT as `upsadmin`, set in `/etc/nut/upsd.users`.
That user may run only `beeper.mute`, `beeper.disable` and `beeper.enable`.
Its password is the NUT one, not the Ubuntu one.
The scripts read it with the 1Password CLI from `op://Personal/NUT-upsadmin-password/password`.
`UPS_NAME`, `NUT_USER` and `NUT_PASSWORD_REF` override the UPS, the user and the 1Password reference.

To turn the beeper off until you turn it back on, run `upscmd -u upsadmin -w eaton@localhost beeper.disable`.

### Desktop notifications

[`notify-ups-office`](./scripts/notify-ups-office) reads `ups.status` with `upsc` every 5 seconds and calls `notify-send` when it changes.
It notifies when the UPS goes on battery, when mains power comes back (with the length of the outage), on low battery, and when it loses or regains contact with the UPS.
The battery, low-battery and lost-contact notifications stay on screen until you close them.

It runs as the user service [`notify-ups-office.service`](./config/systemd/user/notify-ups-office.service), which starts with the desktop session.
It runs as you, so it needs no sudo and no change in `/etc/nut`.
`upsmon` can run a `NOTIFYCMD` too, but as the `nut` user, which cannot reach your desktop without a sudoers rule.

```bash
ln -s ~/.dotfiles/config/systemd/user/notify-ups-office.service ~/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user enable --now notify-ups-office.service
journalctl --user -u notify-ups-office   # each notification is also logged here
```

### Shutdown on low battery

`upsmon` (the `nut-monitor` service) shuts the laptop down when the UPS reports low battery (`LB`), then tells the UPS to cut its outputs.
It needs a `MONITOR` line in `/etc/nut/upsmon.conf` and a matching user in `/etc/nut/upsd.users`.
Without the `MONITOR` line, `upsmon` stops at start with `Fatal error: insufficient power configured!`.

[`configure-ups-office-monitor`](./scripts/configure-ups-office-monitor) adds both.
It logs `upsmon` in as the NUT user `upsmon`, whose password is in 1Password at `op://Personal/NUT-upsmon-password/password`.
`upsmon` reads that password in plain text from `upsmon.conf`, which only root and the `nut` group can read.
The script backs up both files and writes its lines between `# BEGIN upsmon-managed` and `# END upsmon-managed`, so a second run replaces them.

```bash
op item create --category=password --vault=Personal \
  --title="NUT-upsmon-password" --generate-password='letters,digits,32' >/dev/null
op read "op://Personal/NUT-upsmon-password/password" \
  | sudo ~/.dotfiles/scripts/configure-ups-office-monitor
sudo systemctl restart nut-server
sudo systemctl reset-failed nut-monitor
sudo systemctl restart nut-monitor
```

Skip `op item create` if the 1Password item already exists.
To check, `systemctl is-active nut-monitor` prints `active` and `upsc -c eaton` lists `127.0.0.1`.

To watch the UPS switch to battery, run this and unplug the UPS for 20 seconds:

```bash
upslog -s eaton@localhost -l - -i 2 -d 30 \
  -f "%TIME @H:@M:@S% charge=%VAR battery.charge% runtime=%VAR battery.runtime%s load=%VAR ups.load% [%VAR ups.status%]"
```

The status changes from `[OL CHRG]` to `[OB DISCHRG]` and back.
Put no `%` right after a `%VAR ...%` escape: `upslog` reads it as the start of a new escape and prints `INVALID`.

## Webcam

The Razer Kiyo sometimes shows a blurred image when a call starts.
The likely cause is autofocus stopping at the wrong distance.

| Command | What it does |
|---|---|
| [`refocus-webcam`](./scripts/refocus-webcam) | Turns continuous autofocus off and back on, so the camera focuses again. Works during a call. |

The script needs `v4l2-ctl`, from the `v4l-utils` package.
`WEBCAM_NAME` overrides the camera name, `Razer Kiyo` by default.
If the image stays blurred, unplug the camera, or run `sudo usbreset 1532:0e03`.

## Chrome freezes

Chrome sometimes stops taking clicks while the mouse still moves.
[`chrome-freeze`](./scripts/chrome-freeze) collects evidence to find out why.

| Command | What it does |
|---|---|
| `chrome-freeze record` | Every 2 s, logs the CPU of the Chrome browser and GPU processes, and of any other Chrome process above 20 %. |
| `chrome-freeze-snapshot` | Run during a freeze. Saves the CPU, state and kernel wait point of each thread of the browser, GPU and busiest tab processes, plus the last 3 minutes of the recorder log and the journal. |

The recorder runs as the user service [`chrome-freeze-recorder.service`](./config/systemd/user/chrome-freeze-recorder.service).
`make chrome-freeze-install` links and starts it.
Logs and snapshots go to `~/.local/state/chrome-freeze/`.

The CPU figures come from two readings of `/proc`.
The `%CPU` column of `ps` is an average over the whole life of the process, so it misses a short spike.
The snapshot names the focused window only while StreamController runs, because it reads the `ForegroundWindow` lines of its log file.

During a freeze, press the Stream Deck key or run `chrome-freeze-snapshot`, then press Esc.
