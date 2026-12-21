# Use MesloLGS Nerd Font in VS Code, iTerm2 and Terminal.app so prompt icons show,
# and give Powerlevel10k a ready-made config. Needs no input.
# Safe to run again. Previous settings are copied to ~/.config/m4-setup/backup.
# catalog.py embeds this file in catalog.json: run it again after editing.
FAMILY="MesloLGS Nerd Font"
PS_NAME="MesloLGSNF-Regular"
STATE="$HOME/.config/m4-setup"
BACKUP="$STATE/backup/$(date +%Y%m%d-%H%M%S)"

font() {
  ls "$HOME/Library/Fonts/MesloLGSNerdFont-Regular.ttf" /Library/Fonts/MesloLGSNerdFont-Regular.ttf 2>/dev/null | grep -q . && return 0
  local brew=/opt/homebrew/bin/brew
  [ -x "$brew" ] || { echo "   Font missing: also pick MesloLGS Nerd Font"; return 1; }
  "$brew" install --cask font-meslo-lg-nerd-font </dev/null
}

vscode() {
  local dir="$HOME/Library/Application Support/Code/User" key='"terminal\.integrated\.fontFamily"[[:space:]]*:[[:space:]]*'
  local file="$dir/settings.json"
  [ -d "$dir" ] || [ -d "/Applications/Visual Studio Code.app" ] || { echo "   VS Code: not installed, skipped"; return 0; }
  mkdir -p "$dir"
  if [ ! -s "$file" ]; then
    printf '{\n    "terminal.integrated.fontFamily": "%s"\n}\n' "$FAMILY" > "$file" && echo "   VS Code: done"
    return
  fi
  grep -Eq "^[[:space:]]*$key\"$FAMILY\"" "$file" && { echo "   VS Code: already set"; return 0; }
  cp "$file" "$BACKUP/vscode-settings.json" || return 1
  if grep -Eq "^[[:space:]]*$key" "$file"; then
    FONT="$FAMILY" perl -0pi -e 's/^(\s*"terminal\.integrated\.fontFamily"\s*:\s*)"[^"\n]*"/$1"$ENV{FONT}"/m' "$file"
  else
    FONT="$FAMILY" perl -0pi -e 's/^(\s*)\{(\s*\})?/$1 . "{\n    \"terminal.integrated.fontFamily\": \"$ENV{FONT}\"" . (defined $2 ? "\n}" : ",")/e' "$file"
  fi
  if grep -Eq "$key\"$FAMILY\"" "$file"; then echo "   VS Code: done"; return 0; fi
  echo "   VS Code: could not edit settings.json, set terminal.integrated.fontFamily to \"$FAMILY\" yourself"
  return 1
}

# Write the font into iTerm2's settings. iTerm2 must not be running.
iterm_set() {
  local id=com.googlecode.iterm2 pb=/usr/libexec/PlistBuddy new="$BACKUP/iterm2-new.plist" i=0 size guid
  local preset=/Applications/iTerm.app/Contents/Resources/DefaultBookmark.plist
  if defaults read "$id" "New Bookmarks" >/dev/null 2>&1; then
    defaults export "$id" "$BACKUP/iterm2.plist" && cp "$BACKUP/iterm2.plist" "$new" || return 1
  else
    # Never opened: create the first profile from iTerm2's own default
    defaults export "$id" "$new" 2>/dev/null
    [ -s "$new" ] || plutil -create xml1 "$new" || return 1
    guid=$(uuidgen)
    "$pb" -c "Add :'New Bookmarks' array" -c "Add :'New Bookmarks':0 dict" \
      -c "Merge $preset :'New Bookmarks':0" "$new" >/dev/null || return 1
    "$pb" -c "Delete :'New Bookmarks':0:Guid" "$new" >/dev/null 2>&1
    "$pb" -c "Delete :'New Bookmarks':0:Name" "$new" >/dev/null 2>&1
    "$pb" -c "Delete :'Default Bookmark Guid'" "$new" >/dev/null 2>&1
    "$pb" -c "Add :'New Bookmarks':0:Guid string $guid" -c "Add :'New Bookmarks':0:Name string Default" \
      -c "Add :'Default Bookmark Guid' string $guid" "$new" || return 1
  fi
  while "$pb" -c "Print :'New Bookmarks':$i:Guid" "$new" >/dev/null 2>&1; do
    size=$("$pb" -c "Print :'New Bookmarks':$i:'Normal Font'" "$new" 2>/dev/null)
    size="${size##* }"
    case "$size" in ''|*[!0-9.]*) size=13 ;; esac
    "$pb" -c "Set :'New Bookmarks':$i:'Normal Font' $PS_NAME $size" "$new" 2>/dev/null \
      || "$pb" -c "Add :'New Bookmarks':$i:'Normal Font' string $PS_NAME $size" "$new" || return 1
    "$pb" -c "Set :'New Bookmarks':$i:'Use Non-ASCII Font' false" "$new" >/dev/null 2>&1
    i=$((i + 1))
  done
  [ "$i" -gt 0 ] && defaults import "$id" "$new"
}

iterm_when_closed() {
  while pgrep -x iTerm2 >/dev/null; do sleep 1; done
  sleep 2
  iterm_set && touch "$STATE/terminal-font"
}

iterm() {
  [ -d /Applications/iTerm.app ] || { echo "   iTerm2: not installed, skipped"; return 0; }
  # iTerm2 overwrites its settings on quit. If it is open, leave its sessions
  # alone and let a detached process set the font once it is closed.
  if pgrep -x iTerm2 >/dev/null; then
    export PS_NAME STATE BACKUP
    export -f iterm_set iterm_when_closed
    perl -MPOSIX -e 'POSIX::setsid(); exec @ARGV' bash -c iterm_when_closed </dev/null >"$STATE/iterm2.log" 2>&1 &
    PENDING=1
    echo "   iTerm2: is open, the font will be set the next time you quit it"
    return 0
  fi
  iterm_set && echo "   iTerm2: done"
}

# Powerlevel10k: start with its rainbow preset and icons on, instead of the
# setup wizard. An existing ~/.p10k.zsh is never changed.
prompt() {
  local preset=/opt/homebrew/share/powerlevel10k/config/p10k-rainbow.zsh
  [ -f "$preset" ] && [ ! -e "$HOME/.p10k.zsh" ] || return 0
  sed 's/POWERLEVEL9K_MODE=.*/POWERLEVEL9K_MODE=nerdfont-v3/' "$preset" > "$HOME/.p10k.zsh" \
    && echo "   Powerlevel10k: done (run p10k configure to change the style)"
}

terminal() {
  defaults export com.apple.Terminal "$BACKUP/terminal.plist" || return 1
  osascript -e 'tell application "Terminal"' \
    -e "set font name of default settings to \"$PS_NAME\"" \
    -e "set font name of startup settings to \"$PS_NAME\"" \
    -e 'end tell' >/dev/null && echo "   Terminal: done"
}

main() {
  local bad=0
  PENDING=0
  mkdir -p "$BACKUP" && font || return 1
  vscode || bad=1
  iterm || bad=1
  terminal || bad=1
  prompt || bad=1
  [ "$bad" = 0 ] || return 1
  [ "$PENDING" = 1 ] || touch "$STATE/terminal-font"
}
