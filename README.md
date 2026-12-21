# M4 Setup

**[Download for Mac](https://github.com/Lock-Lee/m4-setup/releases/latest/download/M4-Setup.dmg)** · [Website](https://lock-lee.github.io/m4-setup/) · Apple Silicon, macOS 14 or later

![M4 Setup showing the Container / Backend tab](docs/screenshot.jpg)

A small macOS app for setting up an Apple Silicon Mac (M1–M4) for development.
Pick tools from tabs, press **Install**, and the app opens Terminal and runs a
Homebrew-based install script for just the items you picked. Items that are
already installed show as **Installed**.

About 100 tools in 10 tabs: Essentials, Terminal (Powerlevel10k, Nerd Font
and setting it in your terminals, Oh My Zsh, zsh plugins), Editor / IDE, Mobile (Maestro, CocoaPods, JDK 17,
scrcpy…), Languages, Container / Backend (OrbStack, Docker…), API / Network,
CLI, Apps and AI.

The GitHub Pages site lives in `docs/` (download page + `checklist.html`, the earlier one-page checklist).

## Build

Needs the Xcode Command Line Tools (`xcode-select --install`).

```bash
cd M4Setup
./build.sh
```

This writes `M4Setup/build/M4 Setup.app` and `M4Setup/build/M4 Setup.dmg`.
The app is signed ad hoc, so on another Mac right-click it and choose **Open**
the first time.

## Release

Push a version tag. GitHub Actions builds the app and publishes a release with
`M4-Setup.dmg` attached, which the site's Download button picks up:

```bash
git tag v1.1
git push origin v1.1
```

Pull requests run the same build without publishing.

## Add or remove tools

Tools live in `TABS` in `M4Setup/catalog.py`. Each one is a brew formula, a brew
cask or a small script (longer ones live in their own file, like
`terminal-font.sh`). After editing, regenerate `catalog.json` and the icons
(this checks every name against the Homebrew API), then build again:

```bash
curl -fsSL https://formulae.brew.sh/api/cask.json -o /tmp/cask.json
curl -fsSL https://formulae.brew.sh/api/formula.json -o /tmp/formula.json
cd M4Setup
python3 catalog.py /tmp/cask.json /tmp/formula.json
./build.sh
```

Icons come from each project's website or from Simple Icons; put a PNG in
`M4Setup/icons_manual/<id>.png` to override one.

## Check the generated script

```bash
"M4Setup/build/M4 Setup.app/Contents/MacOS/M4Setup" --print-script > /tmp/all.sh
zsh -n /tmp/all.sh
```

## License

[MIT](LICENSE). Tool names and icons belong to their respective owners.
