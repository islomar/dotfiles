zmodload zsh/zprof
# Homebrew
eval "$(/home/linuxbrew/.linuxbrew/bin/brew shellenv)"

export HOMEBREW_NO_PATH_SHADOW_CHECK=1
export PYENV_ROOT="$HOME/.pyenv"
command -v pyenv >/dev/null || export PATH="$PYENV_ROOT/bin:$PATH"
# Load pyenv on first use: "pyenv init" is slow. The shims are on the PATH below, so python works without it.
pyenv() {
  unfunction pyenv
  local original_path="$PATH"
  eval "$(command pyenv init - zsh)"
  # "pyenv init" moves the shims to the front of the PATH. Keep the order set in this file.
  export PATH="$original_path"
  pyenv "$@"
}

# If you come from bash you might have to change your $PATH.
export PATH="$PYENV_ROOT/shims:/usr/local/bin:/usr/bin:/bin:/usr/local/opt/python/libexec/bin:/usr/local/sbin:$GOPATH/bin:$HOME/bin:$DOTFILES_PATH/scripts:$HOME/linuxbrew/.linuxbrew/bin:$PATH"
export PATH="/home/linuxbrew/.linuxbrew/bin:$HOME/.local/bin:$PATH"
GPG_TTY=$(tty)
export GPG_TTY

export FZF_BASE=/usr/local/bin/fzf

# Install Ruby Gems to ~/gems
export GEM_HOME="$HOME/gems"
export PATH="$HOME/gems/bin:$PATH"

# docker-sync
if which ruby >/dev/null && which gem >/dev/null; then
  export PATH="$(ruby -r rubygems -e 'puts Gem.user_dir')/bin:$PATH"
fi

# Path to your oh-my-zsh installation.
export ZSH="$HOME/.oh-my-zsh"

# Set name of the theme to load --- if set to "random", it will
# load a random theme each time oh-my-zsh is loaded, in which case,
# to know which specific one was loaded, run: echo $RANDOM_THEME
# See https://github.com/ohmyzsh/ohmyzsh/wiki/Themes
# Previously: agnoster
ZSH_THEME="powerlevel10k/powerlevel10k"

# Set list of themes to pick from when loading at random
# Setting this variable when ZSH_THEME=random will cause zsh to load
# a theme from this variable instead of looking in ~/.oh-my-zsh/themes/
# If set to an empty array, this variable will have no effect.
# ZSH_THEME_RANDOM_CANDIDATES=( "robbyrussell" "agnoster" )

# Uncomment the following line to use case-sensitive completion.
# CASE_SENSITIVE="true"

# Uncomment the following line to use hyphen-insensitive completion.
# Case-sensitive completion must be off. _ and - will be interchangeable.
# HYPHEN_INSENSITIVE="true"

# Uncomment the following line to disable bi-weekly auto-update checks.
# DISABLE_AUTO_UPDATE="true"

# Uncomment the following line to automatically update without prompting.
# DISABLE_UPDATE_PROMPT="true"

# Uncomment the following line to change how often to auto-update (in days).
# export UPDATE_ZSH_DAYS=13

# Uncomment the following line if pasting URLs and other text is messed up.
# DISABLE_MAGIC_FUNCTIONS=true

# Uncomment the following line to disable colors in ls.
# DISABLE_LS_COLORS="true"

# Uncomment the following line to disable auto-setting terminal title.
# DISABLE_AUTO_TITLE="true"

# Uncomment the following line to enable command auto-correction.
# ENABLE_CORRECTION="true"

# Uncomment the following line to display red dots whilst waiting for completion.
# COMPLETION_WAITING_DOTS="true"

# Uncomment the following line if you want to disable marking untracked files
# under VCS as dirty. This makes repository status check for large repositories
# much, much faster.
# DISABLE_UNTRACKED_FILES_DIRTY="true"

# Uncomment the following line if you want to change the command execution time
# stamp shown in the history command output.
# You can set one of the optional three formats:
# "mm/dd/yyyy"|"dd.mm.yyyy"|"yyyy-mm-dd"
# or set a custom format using the strftime function format specifications,
# see 'man strftime' for details.
# HIST_STAMPS="mm/dd/yyyy"
HIST_STAMPS="%F %T "

# Would you like to use another custom folder than $ZSH/custom?
# ZSH_CUSTOM=/path/to/new-custom-folder

# Which plugins would you like to load?
# Standard plugins can be found in ~/.oh-my-zsh/plugins/*
# Custom plugins may be added to ~/.oh-my-zsh/custom/plugins/
# Example format: plugins=(rails git textmate ruby lighthouse)
# Add wisely, as too many plugins slow down shell startup.
plugins=(git zsh-autosuggestions zsh-syntax-highlighting fzf docker docker-compose symfony z zsh-sdkman kubectl asdf poetry zsh-better-npm-completion)

source $ZSH/oh-my-zsh.sh

# User configuration

# export MANPATH="/usr/local/man:$MANPATH"

# You may need to manually set your language environment
# export LANG=en_US.UTF-8
export LC_ALL=en_US.UTF-8
export LC_CTYPE=en_US.UTF-8

# Preferred editor for local and remote sessions
# if [[ -n $SSH_CONNECTION ]]; then
#   export EDITOR='vim'
# else
#   export EDITOR='mvim'
# fi

# Compilation flags
# export ARCHFLAGS="-arch x86_64"

# Set personal aliases, overriding those provided by oh-my-zsh libs,
# plugins, and themes. Aliases can be placed here, though oh-my-zsh
# users are encouraged to define aliases within the ZSH_CUSTOM folder.
# For a full list of active aliases, run `alias`.
#
# Example aliases
# alias zshconfig="mate ~/.zshrc"
# alias ohmyzsh="mate ~/.oh-my-zsh"

# My aliases
alias brewery='brew update; brew upgrade; brew cleanup; brew doctor'
alias bundletool="java -jar $HOME/bin/bundletool-all-1.16.0.jar"
alias cleanup-docker='docker stop $(docker ps -qa) || true && docker rm $(docker ps -qa) || true && docker system prune -f && docker volume prune -f'
alias cddown="cd $HOME/Downloads"
alias cdw="cd $HOME/workspace"
alias cdwo="cd $HOME/workspace-others"
alias cdwm="cd $HOME/workspace/my-notes"
alias cdt="cd $HOME/tmp"
alias cddot="cd $HOME/workspace/dotfiles"
alias cdd="cd $HOME/Downloads"
alias cdb="cd $HOME/workspace/islomar.github.io"
alias cdwc="cd $HOME/workspace/corporate-hotel-booking"
# bat queries the terminal background and picks the matching theme
export BAT_THEME_DARK="Monokai Extended"
export BAT_THEME_LIGHT="GitHub"
alias cat="bat --theme=auto"
alias pbcopy='xclip -selection clipboard'
alias pbpaste='xclip -selection clipboard -o'
alias please='sudo $(fc -ln -1)'
alias vzsh="vim ~/.zshrc"
alias szsh="source ~/.zshrc"
alias la="ls -lah"
alias lg="lazygit"
alias ls="eza"
alias lzd='lazydocker'
alias gplr="git pull --rebase"
alias gp="git push || say 'Stop the line!'"
alias update_git_repos="$HOME/bin/update_all_git_repos.sh"
alias update-skills="make -C $HOME/workspace/ai-office update-skills"
alias vphpini="vim $(php -i | grep "Loaded Configuration File" | cut -d" " -f 5)"
alias xdebug-enable="mv /usr/local/etc/php/7.4/conf.d/ext-xdebug.ini.bak /usr/local/etc/php/7.4/conf.d/ext-xdebug.ini"
alias xdebug-disable="mv /usr/local/etc/php/7.4/conf.d/ext-xdebug.ini /usr/local/etc/php/7.4/conf.d/ext-xdebug.ini.bak"
alias blackfire-enable="mv /usr/local/etc/php/7.4/conf.d/ext-blackfire.ini.bak /usr/local/etc/php/7.4/conf.d/ext-blackfire.ini"
alias blackfire-disable="mv /usr/local/etc/php/7.4/conf.d/ext-blackfire.ini /usr/local/etc/php/7.4/conf.d/ext-blackfire.ini.bak"
alias dc="$HOME/bin/docker-connect.sh"
alias dl="$HOME/bin/docker-logs.sh"
alias sof="$HOME/bin/show_open_files.sh"
alias say="$HOME/bin/say.sh"
alias openrepo="$HOME/bin/open_repo.sh"
alias gdate="date"
alias java8="sdk default java 8.0.422-albba; java --version"
alias java11="sdk default java 11.0.24-amzn; java --version"
alias java17="sdk default java 17.0.10-amzn; java --version"
alias java21="sdk default java 21.0.2-amzn; java --version"
alias java23="sdk default java 23-amzn; java --version"
alias gsettings="/usr/bin/gsettings"
alias skillspector-docker='docker run --rm -v "$PWD:/scan" skillspector'
alias telegram-claude="claude --channels plugin:telegram@claude-plugins-official"
alias claude-clean='CLAUDE_CONFIG_DIR="$HOME/.claude-clean" claude'

# Use the clean Claude Code profile inside this repository, the normal one elsewhere.
# An explicit CLAUDE_CONFIG_DIR wins.
claude() {
    local clean_repo="$HOME/workspace/ai-coding-crash-course-fork"
    if [[ -z "$CLAUDE_CONFIG_DIR" && "${PWD:A}/" == "${clean_repo:A}"/* ]]; then
        CLAUDE_CONFIG_DIR="$HOME/.claude-clean" command claude "$@"
    else
        command claude "$@"
    fi
}

bash $HOME/bin/docker-aliases.sh

[ -f /usr/local/etc/profile.d/autojump.sh ] && . /usr/local/etc/profile.d/autojump.sh

prompt_context(){} # To hide the user@hostname

test -e "${HOME}/.iterm2_shell_integration.zsh" && source "${HOME}/.iterm2_shell_integration.zsh"

RPROMPT="[%D{%f/%m/%y}|%@]"

if [[ "$unamestr" == 'Linux' ]]; then
    [ -f ~/.fzf.zsh ] && source ~/.fzf.zsh
fi

autoload -U +X bashcompinit && bashcompinit
complete -o nospace -C /usr/bin/terraform terraform

# Load nvm on first use: nvm.sh is slow. The default Node version goes on the PATH now,
# so node, npm and the global npm tools work without it.
export NVM_DIR=~/.nvm
load_nvm() {
  unfunction nvm 2>/dev/null
  [ -s "$NVM_DIR/nvm.sh" ] && . "$NVM_DIR/nvm.sh" "$@"
  [ -s "$NVM_DIR/bash_completion" ] && . "$NVM_DIR/bash_completion"
}
() {
  local default_version
  local -a node_dirs
  [ -r "$NVM_DIR/alias/default" ] && default_version="$(<"$NVM_DIR/alias/default")"
  # Newest installed version that matches the default alias, such as 24, 24.22 or v24.22.2
  [[ "$default_version" =~ '^v?[0-9]+([.][0-9]+)*$' ]] &&
    node_dirs=("$NVM_DIR"/versions/node/v${default_version#v}(|.*)(N/nOn))
  if (( $#node_dirs )); then
    export NVM_BIN="$node_dirs[1]/bin"
    export NVM_INC="$node_dirs[1]/include/node"
    export PATH="$NVM_BIN:$PATH"
    export MANPATH="$node_dirs[1]/share/man:$MANPATH"
    nvm() {
      load_nvm --no-use
      nvm "$@"
    }
  else
    # Aliases such as lts/* need nvm to resolve them
    load_nvm
  fi
}
# Generated for envman. Do not edit.
[ -s "$HOME/.config/envman/load.sh" ] && source "$HOME/.config/envman/load.sh"
source $ZSH_CUSTOM/plugins/zsh-syntax-highlighting/zsh-syntax-highlighting.zsh

# add Pulumi to the PATH
export PATH=$PATH:/home/islomar/.pulumi/bin

# Android configuration
export ANDROID_HOME=$HOME/Android/Sdk
export PATH=$PATH:$ANDROID_HOME/emulator
export PATH=$PATH:$ANDROID_HOME/platform-tools

# To customize prompt, run `p10k configure` or edit ~/.p10k.zsh.
[[ ! -f ~/.p10k.zsh ]] || source ~/.p10k.zsh

# Elixir configuration
ELIXIR_INSTALLS_DIR=$HOME/.elixir-install/installs
export PATH=$ELIXIR_INSTALLS_DIR/otp/28.1/bin:$PATH
export PATH=$ELIXIR_INSTALLS_DIR/elixir/1.19.4-otp-28/bin:$PATH

# vapi
export VAPI_INSTALL="$HOME/.vapi"
export PATH="$VAPI_INSTALL/bin:$PATH"
export MANPATH=""$HOME/.vapi"/share/man:$MANPATH"

# Added by LM Studio CLI (lms)
export PATH="$PATH:/home/islomar/.lmstudio/bin"
# End of LM Studio CLI section

# Needed so that llmfit detects the Docker Model Runner
export DOCKER_MODEL_RUNNER_HOST=http://localhost:12434

export SKILLSPECTOR_PROVIDER=openai
# export OPENAI_API_KEY=<op://vault/item/field>

# bun completions
[ -s "/home/islomar/.bun/_bun" ] && source "/home/islomar/.bun/_bun"

# bun
export BUN_INSTALL="$HOME/.bun"
export PATH="$BUN_INSTALL/bin:$PATH"


# Added by Antigravity CLI installer
export PATH="/home/islomar/.local/bin:$PATH"
