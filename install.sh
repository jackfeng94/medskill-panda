#!/bin/sh
# Medskill Panda Studio: install or update with one command, then start it.
#
#   curl -fsSL https://raw.githubusercontent.com/jackfeng94/medskill-panda/main/install.sh | sh
#
# Downloads the latest version into ~/medskill-panda (replacing an older copy there; your projects
# live in ~/Medskill Panda Projects and are not touched). On macOS it adds "Medskill Panda Studio" to
# ~/Applications. Files fetched with curl carry no "downloaded from the internet" flag, so macOS
# opens the app without the "Apple could not verify..." warning. On Linux it adds a menu entry.
# Run the same command again to update.
#
# Options (environment variables): MEDSKILL_PANDA_DIR (install folder), MEDSKILL_PANDA_REF (branch,
# default main), MEDSKILL_PANDA_NO_START=1 (install only),
# MEDSKILL_PANDA_NO_PDF=1 (skip PyMuPDF), MEDSKILL_PANDA_NO_CLAUDE=1 (do not install Claude Code),
# MEDSKILL_PANDA_ZIP_URL (another archive).
set -eu

REPO="jackfeng94/medskill-panda"
REF="${MEDSKILL_PANDA_REF:-main}"
DEST="${MEDSKILL_PANDA_DIR:-$HOME/medskill-panda}"
URL="${MEDSKILL_PANDA_ZIP_URL:-https://codeload.github.com/$REPO/zip/refs/heads/$REF}"
APP_NAME="Medskill Panda Studio"

say() { printf '%s\n' "$*"; }
fail() { say "Medskill Panda: $*" >&2; exit 1; }

PY=""
for c in python3 /opt/homebrew/bin/python3 /usr/local/bin/python3; do
  if command -v "$c" >/dev/null 2>&1 && "$c" -c 'import sys; sys.exit(sys.version_info < (3, 9))' 2>/dev/null; then
    PY=$(command -v "$c"); break
  fi
done
[ -n "$PY" ] || fail "Python 3.9 or newer is needed. Install it from https://www.python.org/downloads/ and run this command again."
command -v curl >/dev/null 2>&1 || fail "curl is needed."

if [ -e "$DEST" ] && [ ! -f "$DEST/.claude-plugin/plugin.json" ]; then
  fail "$DEST exists and is not a Medskill Panda folder. Move it, or set MEDSKILL_PANDA_DIR to another folder."
fi

TMP=$(mktemp -d 2>/dev/null || mktemp -d -t medskill-panda)
trap 'rm -rf "$TMP"' EXIT INT TERM
say "Downloading Medskill Panda ($REF)..."
curl -fsSL "$URL" -o "$TMP/panda.zip" || fail "download failed: $URL"

# Python unpacks the archive, so unzip is not needed; it keeps the executable bits of the launchers.
"$PY" - "$TMP/panda.zip" "$TMP/x" <<'PYEOF'
import os, sys, zipfile
src, out = sys.argv[1], sys.argv[2]
with zipfile.ZipFile(src) as z:
    for info in z.infolist():
        target = os.path.realpath(os.path.join(out, info.filename))
        if not target.startswith(os.path.realpath(out) + os.sep):
            sys.exit("unsafe path in archive: " + info.filename)
        z.extract(info, out)
        mode = (info.external_attr >> 16) & 0o777
        if mode and not info.is_dir():
            os.chmod(target, mode)
PYEOF
NEW=$(find "$TMP/x" -mindepth 1 -maxdepth 1 -type d | head -n 1)
[ -n "$NEW" ] && [ -f "$NEW/studio/server.py" ] || fail "the download does not contain Medskill Panda Studio"
chmod +x "$NEW/Start Medskill Panda.command" "$NEW/start-studio.sh" 2>/dev/null || true

if [ -e "$DEST" ]; then
  rm -rf "$DEST.previous"
  mv "$DEST" "$DEST.previous"
fi
mkdir -p "$(dirname "$DEST")"
mv "$NEW" "$DEST"
rm -rf "$DEST.previous"
VERSION=$(sed -n 's/.*"version": *"\([^"]*\)".*/\1/p' "$DEST/.claude-plugin/plugin.json" | head -n 1)
say "Installed Medskill Panda ${VERSION:-} in $DEST"
# PyMuPDF lets the agent crop figures and tables out of source PDFs. Installed for this Python, in the
# user's own site-packages; a failure is not fatal (Studio's Setup page has an "Install now" button).
"$PY" -B "$DEST/studio/install_pdf.py" || true
# Claude Code, with Anthropic's own installer, when neither Claude Code nor Codex is on this computer.
# Signing in happens in Studio. MEDSKILL_PANDA_NO_CLAUDE=1 skips it.
"$PY" -B "$DEST/studio/install_cli.py" || true

case "$(uname -s)" in
  Darwin)
    xattr -dr com.apple.quarantine "$DEST" 2>/dev/null || true
    APP="$HOME/Applications/$APP_NAME.app"
    rm -rf "$APP"
    mkdir -p "$APP/Contents/MacOS" "$APP/Contents/Resources"
    # The app opens the launcher in Terminal, so the server's window shows and closing it stops Studio.
    cat > "$APP/Contents/MacOS/studio" <<EOF
#!/bin/sh
open -a Terminal "$DEST/Start Medskill Panda.command"
EOF
    chmod +x "$APP/Contents/MacOS/studio"
    ICON=""
    if command -v sips >/dev/null 2>&1 && command -v iconutil >/dev/null 2>&1 && [ -f "$DEST/assets/logo.png" ]; then
      SET="$TMP/panda.iconset"; mkdir -p "$SET"
      for s in 16 32 128 256 512; do
        sips -z $s $s "$DEST/assets/logo.png" --out "$SET/icon_${s}x${s}.png" >/dev/null 2>&1 || true
        d=$((s * 2))
        sips -z $d $d "$DEST/assets/logo.png" --out "$SET/icon_${s}x${s}@2x.png" >/dev/null 2>&1 || true
      done
      iconutil -c icns "$SET" -o "$APP/Contents/Resources/panda.icns" >/dev/null 2>&1 && ICON="panda"
    fi
    cat > "$APP/Contents/Info.plist" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>CFBundleName</key><string>$APP_NAME</string>
  <key>CFBundleDisplayName</key><string>$APP_NAME</string>
  <key>CFBundleIdentifier</key><string>io.github.jackfeng94.medskill-panda-studio</string>
  <key>CFBundleExecutable</key><string>studio</string>
  <key>CFBundlePackageType</key><string>APPL</string>
  <key>CFBundleShortVersionString</key><string>${VERSION:-1.0}</string>
  <key>CFBundleIconFile</key><string>$ICON</string>
  <key>LSMinimumSystemVersion</key><string>10.13</string>
</dict></plist>
EOF
    say "Added \"$APP_NAME\" to $HOME/Applications: open it from Launchpad or Spotlight next time."
    LAUNCH="open \"$APP\""
    ;;
  *)
    if [ -d "$HOME/.local/share" ] || mkdir -p "$HOME/.local/share/applications" 2>/dev/null; then
      mkdir -p "$HOME/.local/share/applications"
      cat > "$HOME/.local/share/applications/medskill-panda-studio.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=$APP_NAME
Exec=sh "$DEST/start-studio.sh"
Icon=$DEST/assets/logo.png
Terminal=true
Categories=Education;Science;
EOF
      say "Added \"$APP_NAME\" to the applications menu."
    fi
    LAUNCH="sh \"$DEST/start-studio.sh\""
    ;;
esac

if [ "${MEDSKILL_PANDA_NO_START:-0}" = "1" ]; then
  say "Start it later with: $LAUNCH"
  exit 0
fi
say "Starting Studio..."
case "$(uname -s)" in
  Darwin) open "$HOME/Applications/$APP_NAME.app" ;;
  *) trap - EXIT INT TERM; rm -rf "$TMP"; cd "$DEST" && exec "$PY" -B studio/server.py ;;
esac
