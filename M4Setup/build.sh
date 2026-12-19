#!/bin/zsh
# Build "M4 Setup.app" and "M4 Setup.dmg"
set -euo pipefail
cd "$(dirname "$0")"
OUT=build
VERSION="${VERSION:-1.0}"
APP="$OUT/M4 Setup.app"
rm -rf "$OUT" && mkdir -p "$APP/Contents/MacOS" "$APP/Contents/Resources"

# catalog + icons (run catalog.py first)
[ -f catalog.json ] || { echo "catalog.json missing: run python3 catalog.py cask.json formula.json first"; exit 1; }

# icon
swiftc -O icon.swift -o "$OUT/mkicon"
"$OUT/mkicon" "$OUT/icon.png"
SET="$OUT/AppIcon.iconset"; mkdir -p "$SET"
for s in 16 32 128 256 512; do
  sips -z $s $s "$OUT/icon.png" --out "$SET/icon_${s}x${s}.png" >/dev/null
  sips -z $((s*2)) $((s*2)) "$OUT/icon.png" --out "$SET/icon_${s}x${s}@2x.png" >/dev/null
done
iconutil -c icns "$SET" -o "$APP/Contents/Resources/AppIcon.icns"

# app
swiftc -O -parse-as-library main.swift -o "$APP/Contents/MacOS/M4Setup" -target arm64-apple-macos14.0
cat > "$APP/Contents/Info.plist" <<'PLIST'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>CFBundleName</key><string>M4 Setup</string>
  <key>CFBundleDisplayName</key><string>M4 Setup</string>
  <key>CFBundleIdentifier</key><string>local.m4setup</string>
  <key>CFBundleExecutable</key><string>M4Setup</string>
  <key>CFBundleIconFile</key><string>AppIcon</string>
  <key>CFBundlePackageType</key><string>APPL</string>
  <key>CFBundleShortVersionString</key><string>1.0</string>
  <key>CFBundleVersion</key><string>1</string>
  <key>LSMinimumSystemVersion</key><string>14.0</string>
  <key>NSHighResolutionCapable</key><true/>
</dict></plist>
PLIST
cp catalog.json "$APP/Contents/Resources/"
cp -R icons "$APP/Contents/Resources/icons"
plutil -replace CFBundleShortVersionString -string "$VERSION" "$APP/Contents/Info.plist"
plutil -replace CFBundleVersion -string "$VERSION" "$APP/Contents/Info.plist"
codesign --force --deep -s - "$APP"

# dmg
STAGE="$OUT/dmg"; mkdir -p "$STAGE"
cp -R "$APP" "$STAGE/"
ln -s /Applications "$STAGE/Applications"
hdiutil create -volname "M4 Setup" -srcfolder "$STAGE" -ov -format UDZO "$OUT/M4 Setup.dmg" >/dev/null
echo "OK: $OUT/M4 Setup.dmg"
