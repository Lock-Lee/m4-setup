# Use MesloLGS Nerd Font in VS Code, iTerm2 and Terminal.app so prompt icons show.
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

iterm() {
  local id=com.googlecode.iterm2 pb=/usr/libexec/PlistBuddy new="$BACKUP/iterm2-new.plist" i=0 waited=0 size
  if ! defaults read "$id" "New Bookmarks" >/dev/null 2>&1; then
    [ -d /Applications/iTerm.app ] || { echo "   iTerm2: not installed, skipped"; return 0; }
    echo "   iTerm2: open it once, quit it, then run this item again"
    return 1
  fi
  # iTerm2 overwrites its settings on quit, so it must be closed first
  if pgrep -x iTerm2 >/dev/null; then
    echo "   iTerm2: click its window and press Cmd+Q to continue (waiting up to 5 minutes)"
    while pgrep -x iTerm2 >/dev/null; do
      [ "$waited" -lt 300 ] || { echo "   iTerm2: still open, quit it and run this item again"; return 1; }
      sleep 1
      waited=$((waited + 1))
    done
    sleep 2
  fi
  defaults export "$id" "$BACKUP/iterm2.plist" && cp "$BACKUP/iterm2.plist" "$new" || return 1
  while "$pb" -c "Print :'New Bookmarks':$i:Guid" "$new" >/dev/null 2>&1; do
    size=$("$pb" -c "Print :'New Bookmarks':$i:'Normal Font'" "$new" 2>/dev/null)
    size="${size##* }"
    case "$size" in ''|*[!0-9.]*) size=13 ;; esac
    "$pb" -c "Set :'New Bookmarks':$i:'Normal Font' $PS_NAME $size" "$new" 2>/dev/null \
      || "$pb" -c "Add :'New Bookmarks':$i:'Normal Font' string $PS_NAME $size" "$new" || return 1
    "$pb" -c "Set :'New Bookmarks':$i:'Use Non-ASCII Font' false" "$new" >/dev/null 2>&1
    i=$((i + 1))
  done
  [ "$i" -gt 0 ] && defaults import "$id" "$new" && echo "   iTerm2: done" || return 1
  [ "$waited" = 0 ] || open -a iTerm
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
  mkdir -p "$BACKUP" && font || return 1
  vscode || bad=1
  iterm || bad=1
  terminal || bad=1
  [ "$bad" = 0 ] && touch "$STATE/terminal-font"
}
