#!/usr/bin/env python3
"""Build catalog.json + icons for the M4 Setup app

Edit the items in TABS below, then run:
  python3 catalog.py <cask.json> <formula.json>
(json files from https://formulae.brew.sh/api/cask.json and formula.json)

Each item: (id, kind, token, name, note, simple-icons slug, SF Symbol, recommended)
  kind: f = brew formula, c = brew cask, s = script (see SCRIPTS)
"""
import json, sys, os, re, urllib.request, urllib.parse, struct

TABS = [
 ("essentials", "Essentials", "star.fill", [
  ("git", "f", "git", "git", "Version control", "git", "arrow.triangle.branch", 1),
  ("gh", "f", "gh", "GitHub CLI", "PRs and issues from the terminal", "github", "person.2.circle.fill", 1),
  ("zshrc", "s", "", "~/.zshrc variables", "JAVA_HOME, ANDROID_HOME, PATH, nvm", "zsh", "terminal.fill", 1),
  ("xcodes", "c", "xcodes-app", "Xcodes", "Install and switch Xcode versions", "xcode", "hammer.fill", 0),
  ("rosetta", "s", "", "Rosetta 2", "Run older Intel apps", "apple", "arrow.triangle.2.circlepath", 0),
  ("raycast", "c", "raycast", "Raycast", "Spotlight replacement + extensions", "raycast", "magnifyingglass", 0),
  ("rectangle", "c", "rectangle", "Rectangle", "Window snapping shortcuts", "", "rectangle.split.2x1", 0),
 ]),
 ("terminal", "Terminal", "terminal.fill", [
  ("p10k", "f", "powerlevel10k", "Powerlevel10k", "Fast, configurable zsh theme", "", "bolt.fill", 0),
  ("nerdfont", "c", "font-meslo-lg-nerd-font", "MesloLGS Nerd Font", "Icon font for Powerlevel10k", "", "textformat", 0),
  ("termfont", "s", "", "Terminal icon font", "Use MesloLGS Nerd Font in VS Code, iTerm2 and Terminal", "", "textformat.size", 0),
  ("ohmyzsh", "s", "", "Oh My Zsh", "zsh plugin and theme framework", "", "circle.grid.cross.fill", 0),
  ("zshauto", "f", "zsh-autosuggestions", "zsh-autosuggestions", "Suggests commands from history", "", "text.cursor", 0),
  ("zshsyntax", "f", "zsh-syntax-highlighting", "zsh-syntax-highlighting", "Colors commands as you type", "", "paintpalette.fill", 0),
  ("starship", "f", "starship", "Starship", "Cross-shell prompt (use instead of Powerlevel10k)", "starship", "sparkles", 0),
  ("iterm2", "c", "iterm2", "iTerm2", "Popular terminal", "iterm2", "terminal", 0),
  ("ghostty", "c", "ghostty", "Ghostty", "Fast GPU terminal", "ghostty", "terminal", 0),
  ("warp", "c", "warp", "Warp", "Terminal with AI", "warp", "terminal", 0),
 ]),
 ("editors", "Editor / IDE", "chevron.left.forwardslash.chevron.right", [
  ("vscode", "c", "visual-studio-code", "VS Code", "Code editor", "", "chevron.left.forwardslash.chevron.right", 1),
  ("zed", "c", "zed", "Zed", "Very fast editor", "zedindustries", "bolt.fill", 0),
  ("sublime", "c", "sublime-text", "Sublime Text", "Lightweight editor", "sublimetext", "doc.text", 0),
  ("jetbrains", "c", "jetbrains-toolbox", "JetBrains Toolbox", "Install IntelliJ, WebStorm, etc.", "jetbrains", "wrench.and.screwdriver.fill", 0),
  ("android", "c", "android-studio", "Android Studio", "Android SDK + Emulator", "androidstudio", "iphone.gen3", 1),
  ("ghdesktop", "c", "github", "GitHub Desktop", "Git GUI", "github", "macwindow", 0),
  ("fork", "c", "fork", "Fork", "Git client", "", "arrow.triangle.branch", 0),
 ]),
 ("mobile", "Mobile", "iphone", [
  ("maestro", "s", "", "Maestro", "UI testing for iOS / Android", "", "theatermasks.fill", 0),
  ("watchman", "f", "watchman", "Watchman", "File watcher for React Native", "", "eye.fill", 1),
  ("cocoapods", "f", "cocoapods", "CocoaPods", "iOS dependency manager", "cocoapods", "shippingbox.fill", 1),
  ("zulu", "c", "zulu@17", "JDK 17 (Zulu)", "For Android / React Native", "openjdk", "cup.and.saucer.fill", 1),
  ("flutter", "c", "flutter", "Flutter", "Flutter SDK", "flutter", "bird.fill", 0),
  ("fastlane", "f", "fastlane", "fastlane", "Automate builds and store releases", "fastlane", "airplane", 0),
  ("eas", "s", "", "EAS CLI", "Build/submit Expo apps (needs Node)", "expo", "e.circle.fill", 0),
  ("scrcpy", "f", "scrcpy", "scrcpy", "Mirror Android screen to Mac", "", "rectangle.on.rectangle", 0),
  ("adb", "c", "android-platform-tools", "Android platform-tools", "adb, fastboot without Android Studio", "android", "cable.connector", 0),
  ("reactotron", "c", "reactotron", "Reactotron", "debug React Native", "", "ant.fill", 0),
  ("proxyman", "c", "proxyman", "Proxyman", "Inspect HTTP(S) from devices", "", "network.badge.shield.half.filled", 0),
  ("xcbeautify", "f", "xcbeautify", "xcbeautify", "Readable xcodebuild output", "", "text.alignleft", 0),
  ("swiftlint", "f", "swiftlint", "SwiftLint", "Lint Swift code", "swift", "checkmark.seal", 0),
 ]),
 ("runtime", "Languages", "cube.fill", [
  ("nvm", "s", "", "nvm + Node LTS", "Node version manager", "nodedotjs", "hexagon.fill", 1),
  ("pnpm", "f", "pnpm", "pnpm", "Fast, disk-efficient package manager", "pnpm", "shippingbox", 0),
  ("bun", "s", "", "Bun", "JS runtime + package manager", "bun", "circle.hexagongrid.fill", 0),
  ("deno", "f", "deno", "Deno", "JS/TS runtime", "deno", "circle.fill", 0),
  ("uv", "f", "uv", "uv", "Python versions + packages", "uv", "chevron.left.slash.chevron.right", 0),
  ("go", "f", "go", "Go", "Go language", "go", "g.circle.fill", 0),
  ("rustup", "f", "rustup", "Rust (rustup)", "Rust toolchain", "rust", "gearshape.2.fill", 0),
  ("rbenv", "f", "rbenv", "rbenv", "Ruby version manager", "ruby", "diamond.fill", 0),
 ]),
 ("backend", "Container / Backend", "server.rack", [
  ("orbstack", "c", "orbstack", "OrbStack", "Fast, light Docker + Linux VMs", "", "shippingbox.circle.fill", 0),
  ("docker", "c", "docker-desktop", "Docker Desktop", "Official Docker app", "docker", "shippingbox.fill", 0),
  ("kubectl", "f", "kubernetes-cli", "kubectl", "Kubernetes CLI", "kubernetes", "helm", 0),
  ("k9s", "f", "k9s", "k9s", "Kubernetes terminal UI", "", "dog.fill", 0),
  ("helm", "f", "helm", "Helm", "Kubernetes package manager", "helm", "helm", 0),
  ("postgres", "f", "postgresql@17", "PostgreSQL 17", "Database", "postgresql", "cylinder.split.1x2.fill", 0),
  ("redis", "f", "redis", "Redis", "cache / key-value", "redis", "bolt.horizontal.fill", 0),
  ("tableplus", "c", "tableplus", "TablePlus", "Database GUI", "", "tablecells", 0),
  ("dbeaver", "c", "dbeaver-community", "DBeaver", "Free database GUI", "dbeaver", "tablecells.fill", 0),
  ("compass", "c", "mongodb-compass", "MongoDB Compass", "MongoDB GUI", "mongodb", "leaf.fill", 0),
  ("awscli", "f", "awscli", "AWS CLI", "AWS command line", "", "cloud.fill", 0),
  ("gcloud", "c", "gcloud-cli", "Google Cloud CLI", "gcloud", "googlecloud", "cloud", 0),
  ("opentofu", "f", "opentofu", "OpenTofu", "Infrastructure as code", "opentofu", "square.stack.3d.up.fill", 0),
 ]),
 ("api", "API / Network", "network", [
  ("postman", "c", "postman", "Postman", "API testing", "postman", "paperplane.fill", 1),
  ("bruno", "c", "bruno", "Bruno", "Git-friendly API client", "bruno", "paperplane", 0),
  ("insomnia", "c", "insomnia", "Insomnia", "API client", "insomnia", "moon.fill", 0),
  ("ngrok", "c", "ngrok", "ngrok", "Expose localhost to the internet", "ngrok", "network", 1),
  ("httpie", "f", "httpie", "HTTPie", "Friendly curl", "", "arrow.left.arrow.right", 0),
  ("charles", "c", "charles", "Charles", "HTTP proxy", "", "eye.trianglebadge.exclamationmark", 0),
  ("wireshark", "c", "wireshark-app", "Wireshark", "Packet capture", "wireshark", "waveform.path.ecg", 0),
 ]),
 ("cli", "CLI", "terminal", [
  ("make", "f", "make", "GNU make", "GNU version of make", "gnu", "hammer.fill", 1),
  ("imagesnap", "f", "imagesnap", "imagesnap", "Capture webcam photos from CLI", "", "camera.fill", 1),
  ("jq", "f", "jq", "jq", "JSON processor", "", "curlybraces", 0),
  ("yq", "f", "yq", "yq", "YAML processor", "", "list.bullet.indent", 0),
  ("ripgrep", "f", "ripgrep", "ripgrep", "Very fast text search (rg)", "", "magnifyingglass", 0),
  ("fd", "f", "fd", "fd", "Friendly find", "", "doc.text.magnifyingglass", 0),
  ("fzf", "f", "fzf", "fzf", "fuzzy finder", "", "line.3.horizontal.decrease", 0),
  ("bat", "f", "bat", "bat", "cat with syntax highlighting", "", "doc.plaintext", 0),
  ("eza", "f", "eza", "eza", "Modern ls", "", "list.bullet", 0),
  ("zoxide", "f", "zoxide", "zoxide", "Smarter cd", "", "folder.fill", 0),
  ("tlrc", "f", "tlrc", "tldr", "Command examples", "", "book.fill", 0),
  ("wget", "f", "wget", "wget", "Download files", "gnu", "arrow.down.circle", 0),
  ("btop", "f", "btop", "btop", "CPU / memory monitor", "", "gauge.with.dots.needle.67percent", 0),
  ("lazygit", "f", "lazygit", "lazygit", "Git terminal UI", "", "arrow.triangle.merge", 0),
  ("tmux", "f", "tmux", "tmux", "Terminal multiplexer", "tmux", "rectangle.split.3x1", 0),
  ("tree", "f", "tree", "tree", "Directory tree view", "", "list.bullet.indent", 0),
 ]),
 ("apps", "Apps", "square.grid.2x2.fill", [
  ("chrome", "c", "google-chrome", "Google Chrome", "Browser", "googlechrome", "globe", 0),
  ("firefoxdev", "c", "firefox@developer-edition", "Firefox Developer", "Browser for developers", "firefoxbrowser", "globe", 0),
  ("figma", "c", "figma", "Figma", "UI design", "figma", "paintbrush.pointed.fill", 0),
  ("slack", "c", "slack", "Slack", "Team chat", "", "bubble.left.and.bubble.right.fill", 0),
  ("discord", "c", "discord", "Discord", "Chat / communities", "discord", "bubble.left.fill", 0),
  ("notion", "c", "notion", "Notion", "Notes / docs", "notion", "doc.richtext", 0),
  ("obsidian", "c", "obsidian", "Obsidian", "Markdown notes", "obsidian", "note.text", 0),
  ("1password", "c", "1password", "1Password", "Password manager", "1password", "key.fill", 0),
  ("maccy", "c", "maccy", "Maccy", "Clipboard history", "", "doc.on.clipboard", 0),
  ("stats", "c", "stats", "Stats", "System stats in menu bar", "", "chart.bar.fill", 0),
  ("alttab", "c", "alt-tab", "AltTab", "Windows-style window switcher", "", "rectangle.stack", 0),
  ("keka", "c", "keka", "Keka", "zip / rar / 7z archiver", "", "archivebox.fill", 0),
  ("appcleaner", "c", "appcleaner", "AppCleaner", "Uninstall apps cleanly", "", "trash.fill", 0),
  ("blackhole", "c", "blackhole-2ch", "BlackHole 2ch", "Virtual audio driver", "", "waveform", 1),
 ]),
 ("ai", "AI", "brain.head.profile", [
  ("claude", "c", "claude", "Claude", "Claude desktop app", "claude", "sparkle", 0),
  ("claudecode", "c", "claude-code", "Claude Code", "AI coding agent in the terminal", "claude", "chevron.left.forwardslash.chevron.right", 0),
  ("chatgpt", "c", "chatgpt", "ChatGPT", "ChatGPT desktop app", "", "bubble.left.circle.fill", 0),
  ("codex", "c", "codex", "Codex CLI", "OpenAI coding agent", "", "terminal.fill", 0),
  ("ollama", "c", "ollama-app", "Ollama", "Run local AI models", "ollama", "cpu.fill", 0),
  ("lmstudio", "c", "lm-studio", "LM Studio", "Run local AI models (GUI)", "", "cpu", 0),
 ]),
]

def embed(name):
    """A bash file in this folder that defines main(), as a script item"""
    body = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), name)).read()
    return f"bash <<'M4SCRIPT'\n{body}main\nM4SCRIPT"

# Scripts for kind s: (check paths, script). ~ = home, * = glob
SCRIPTS = {
 "rosetta": (["/Library/Apple/usr/libexec/oah/libRosettaRuntime"], "softwareupdate --install-rosetta --agree-to-license"),
 "nvm": (["~/.nvm/nvm.sh"], 'curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/master/install.sh | PROFILE=/dev/null bash\nexport NVM_DIR="$HOME/.nvm"; . "$NVM_DIR/nvm.sh"\nnvm install --lts'),
 "bun": (["~/.bun/bin/bun"], "curl -fsSL https://bun.sh/install | bash"),
 "maestro": (["~/.maestro/bin/maestro"], 'curl -fsSL "https://get.maestro.mobile.dev" | bash'),
 "eas": (["~/.nvm/versions/node/*/bin/eas"], '[ -s "$HOME/.nvm/nvm.sh" ] && . "$HOME/.nvm/nvm.sh"\nif command -v npm >/dev/null; then npm install -g eas-cli; else echo "Skipping EAS CLI: Node not found (also pick nvm + Node LTS)"; fi'),
 "zshrc": (["zshrc-marker"], ""),
 "ohmyzsh": (["~/.oh-my-zsh/oh-my-zsh.sh"], 'RUNZSH=no CHSH=no sh -c "$(curl -fsSL https://raw.githubusercontent.com/ohmyzsh/ohmyzsh/master/tools/install.sh)" "" --unattended --keep-zshrc'),
 "termfont": (["~/.config/m4-setup/terminal-font"], embed("terminal-font.sh")),
}
# Lines appended to ~/.zshrc when the item is picked, in this order
# (Oh My Zsh first, syntax highlighting must be last)
ZSHRC = {
 "ohmyzsh": ['export ZSH="$HOME/.oh-my-zsh"', 'source $ZSH/oh-my-zsh.sh'],
 "p10k": ['source /opt/homebrew/share/powerlevel10k/powerlevel10k.zsh-theme', '[[ -f ~/.p10k.zsh ]] && source ~/.p10k.zsh'],
 "starship": ['eval "$(starship init zsh)"'],
 "fzf": ['source <(fzf --zsh)'],
 "zoxide": ['eval "$(zoxide init zsh)"'],
 "zshauto": ['source /opt/homebrew/share/zsh-autosuggestions/zsh-autosuggestions.zsh'],
 "zshsyntax": ['source /opt/homebrew/share/zsh-syntax-highlighting/zsh-syntax-highlighting.zsh'],
}
# Script run order (prerequisites first)
SCRIPT_ORDER = ["ohmyzsh", "rosetta", "nvm", "bun", "eas", "maestro", "zshrc", "termfont"]

SI_VER = "16.41.0"
HOMEPAGES = {"ohmyzsh": "https://ohmyz.sh", "maestro": "https://maestro.dev", "nvm": "", "bun": "https://bun.sh"}
MANUAL = "icons_manual"  # <id>.png here overrides the fetched icon

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "m4setup-build"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.read()

def png_size(b):
    if b[:8] != b"\x89PNG\r\n\x1a\n": return 0
    return struct.unpack(">I", b[16:20])[0]

def main(cask_path, formula_path):
    casks = {c["token"]: c for c in json.load(open(cask_path))}
    formulas = {f["name"]: f for f in json.load(open(formula_path))}
    si = json.loads(get(f"https://cdn.jsdelivr.net/npm/simple-icons@{SI_VER}/data/simple-icons.json"))
    si = si if isinstance(si, list) else si.get("icons", [])
    import re
    def slug(t): return t.get("slug") or re.sub(r"[^a-z0-9]", "", t["title"].lower().replace("+", "plus").replace(".", "dot"))
    sihex = {slug(t): t["hex"] for t in si}

    os.makedirs("icons", exist_ok=True)
    out, problems = [], []
    for tid, ttitle, tsym, items in TABS:
        tools = []
        for (i, kind, token, name, note, sis, sym, rec) in items:
            t = {"id": i, "kind": kind, "token": token, "name": name, "note": note, "symbol": sym, "rec": bool(rec)}
            if i in ZSHRC: t["zshrc"] = ZSHRC[i]
            homepage = ""
            if kind == "c":
                c = casks.get(token)
                if not c: problems.append(f"cask not found: {token}"); continue
                homepage = c.get("homepage") or ""
                apps = []
                for a in c.get("artifacts", []):
                    for v in a.get("app", []) if isinstance(a, dict) else []:
                        if isinstance(v, str): apps.append(v)
                        elif isinstance(v, dict) and v.get("target"): apps.append(v["target"])
                t["apps"] = apps
                if c.get("deprecated") or c.get("disabled"): problems.append(f"cask deprecated: {token}")
            elif kind == "f":
                f = formulas.get(token)
                if not f: problems.append(f"formula not found: {token}"); continue
                homepage = f.get("homepage") or ""
                if f.get("deprecated") or f.get("disabled"): problems.append(f"formula deprecated: {token}")
            else:
                chk, script = SCRIPTS[i]
                t["check"], t["script"] = chk, script
                homepage = HOMEPAGES.get(i, "")
            mp = os.path.join(MANUAL, f"{i}.png")
            if os.path.exists(mp):
                open(f"icons/{i}.png", "wb").write(open(mp, "rb").read())
                t["icon"] = f"{i}.png"; tools.append(t); continue
            # Icons: apps (casks) try the official site icon first, CLIs try Simple Icons first
            def try_si():
                if sis and sis in sihex:
                    svg = get(f"https://cdn.jsdelivr.net/npm/simple-icons@{SI_VER}/icons/{sis}.svg")
                    open(f"icons/{i}.svg", "wb").write(svg)
                    t["icon"], t["hex"] = f"{i}.svg", sihex[sis]
                    return True
                if sis: problems.append(f"simple-icons missing: {sis}")
                return False
            def try_site():
                host = urllib.parse.urlparse(homepage).hostname or ""
                if not host or host.endswith("github.com") or host.endswith("github.io") or host.endswith("gnu.org") and i != "make":
                    return False
                b = b""
                try:  # apple-touch-icon from the official site (180px)
                    html = get(homepage)[:400000].decode("utf-8", "ignore")
                    cands = []
                    for tag in re.findall(r"<link[^>]+>", html, re.I):
                        rel = (re.search(r'rel=["\']([^"\']+)', tag, re.I) or [None, ""])[1].lower()
                        href = (re.search(r'href=["\']([^"\']+)', tag, re.I) or [None, ""])[1]
                        if not href or "icon" not in rel: continue
                        sz = re.search(r'sizes=["\'](\d+)', tag)
                        score = (2 if "apple-touch" in rel else 1, int(sz[1]) if sz else 0)
                        cands.append((score, urllib.parse.urljoin(homepage, href)))
                    cands.append(((1, 0), urllib.parse.urljoin(homepage, "/apple-touch-icon.png")))
                    for _, u in sorted(cands, reverse=True):
                        try:
                            x = get(u)
                            if png_size(x) >= 64: b = x; break
                        except Exception: pass
                except Exception:
                    pass
                if not b:
                    try:
                        b = get(f"https://www.google.com/s2/favicons?domain={host}&sz=128")
                    except Exception:
                        return False
                if png_size(b) < 64: return False
                open(f"icons/{i}.png", "wb").write(b)
                t["icon"] = f"{i}.png"
                return True
            order = (try_site, try_si) if kind == "c" else (try_si, try_site)
            for fn in order:
                if fn(): break
            tools.append(t)
        out.append({"id": tid, "title": ttitle, "symbol": tsym, "tools": tools})
    json.dump({"tabs": out, "scriptOrder": SCRIPT_ORDER, "zshrcOrder": list(ZSHRC)}, open("catalog.json", "w"), ensure_ascii=False, indent=1)
    n = sum(len(x["tools"]) for x in out)
    withicon = sum(1 for x in out for t in x["tools"] if "icon" in t)
    print(f"{n} items, {withicon} with official icons")
    for p in problems: print("!", p)
    for x in out:
        for t in x["tools"]:
            if "icon" not in t: print("  SF Symbol fallback:", t["id"])

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
