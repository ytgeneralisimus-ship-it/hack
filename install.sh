#!/usr/bin/env bash
set -e

REPO="ytgeneralisimus-ship-it/hack"
REF="${NULLPOINT_REF:-main}"
PORT="${NULLPOINT_PORT:-8000}"
INSTALL_DIR="${NULLPOINT_DIR:-$HOME/.nullpoint}"
MODE="web"

while [ "$#" -gt 0 ]; do
  case "$1" in
    --cli) MODE="cli"; shift ;;
    --web) MODE="web"; shift ;;
    --port) PORT="$2"; shift 2 ;;
    --port=*) PORT="${1#*=}"; shift ;;
    --help|-h)
      echo "NULLPOINT installer"
      echo "usage: install.sh [--cli] [--web] [--port N]"
      echo "env: NULLPOINT_REF (branch or tag, default main), NULLPOINT_PORT (default 8000), NULLPOINT_DIR"
      exit 0 ;;
    *) echo "[nullpoint] unknown option: $1"; exit 1 ;;
  esac
done

if [ -n "${TERMUX_VERSION:-}" ] || [ -d "/data/data/com.termux" ]; then
  PLATFORM="termux"
elif [ "$(uname -s 2>/dev/null)" = "Darwin" ]; then
  PLATFORM="macos"
elif grep -qi microsoft /proc/version 2>/dev/null; then
  PLATFORM="wsl"
else
  PLATFORM="unix"
fi
echo "[nullpoint] platform detected: $PLATFORM"

if [ "$PLATFORM" = "termux" ] && ! command -v curl >/dev/null 2>&1 && ! command -v wget >/dev/null 2>&1; then
  echo "[nullpoint] installing curl ..."
  pkg install -y curl >/dev/null 2>&1 || true
fi

TMP="$(mktemp -d 2>/dev/null || mktemp -d -t nullpoint)"
TARBALL="$TMP/nullpoint.tar.gz"
URL="https://github.com/$REPO/archive/refs/heads/$REF.tar.gz"
echo "[nullpoint] downloading $REF ..."
if command -v curl >/dev/null 2>&1; then
  curl -fsSL --retry 2 -o "$TARBALL" "$URL"
elif command -v wget >/dev/null 2>&1; then
  wget -q -O "$TARBALL" "$URL"
else
  echo "[nullpoint] curl or wget is required"
  exit 1
fi

tar -xzf "$TARBALL" -C "$TMP"
SRC=""
for d in "$TMP"/*/; do
  SRC="${d%/}"
  break
done
if [ -z "$SRC" ] || [ ! -f "$SRC/index.html" ]; then
  echo "[nullpoint] download failed"
  exit 1
fi

mkdir -p "$INSTALL_DIR"
cp -R "$SRC/." "$INSTALL_DIR/"
rm -rf "$TMP"
chmod +x "$INSTALL_DIR/nullpoint.py" 2>/dev/null || true
echo "[nullpoint] installed to $INSTALL_DIR"

PY="$(command -v python3 2>/dev/null || command -v python 2>/dev/null || true)"
if [ -z "$PY" ] && [ "$PLATFORM" = "termux" ]; then
  echo "[nullpoint] installing python ..."
  pkg install -y python >/dev/null 2>&1 || true
  PY="$(command -v python3 2>/dev/null || command -v python 2>/dev/null || true)"
fi

if [ "$PLATFORM" = "termux" ]; then
  BIN="${PREFIX:-/data/data/com.termux/files/usr}/bin"
else
  BIN="$HOME/.local/bin"
fi
mkdir -p "$BIN"
cp "$INSTALL_DIR/nullpoint.py" "$BIN/nullpoint"
chmod +x "$BIN/nullpoint"
case ":$PATH:" in
  *":$BIN:"*) ;;
  *) echo "[nullpoint] add to PATH: export PATH=\"$BIN:\$PATH\"" ;;
esac

if [ "$MODE" = "cli" ]; then
  if [ -z "$PY" ]; then
    echo "[nullpoint] python 3 is required for CLI mode"
    echo "[nullpoint] termux: pkg install python"
    exit 1
  fi
  if ! [ -t 0 ] && ( true < /dev/tty ) 2>/dev/null; then
    exec < /dev/tty
  fi
  cd "$INSTALL_DIR"
  exec "$PY" "$INSTALL_DIR/nullpoint.py"
fi

if [ -z "$PY" ]; then
  echo "[nullpoint] python 3 not found"
  echo "[nullpoint] termux: pkg install python"
  echo "[nullpoint] or open $INSTALL_DIR/index.html in a browser"
  exit 1
fi

cd "$INSTALL_DIR"
"$PY" -m http.server "$PORT" --bind 127.0.0.1 >/dev/null 2>&1 &
SERVER_PID=$!
trap 'kill "$SERVER_PID" 2>/dev/null || true' EXIT INT TERM
sleep 1
WEB_URL="http://127.0.0.1:$PORT/"
OPENED=0
if [ "$PLATFORM" = "termux" ] && command -v termux-open-url >/dev/null 2>&1; then
  termux-open-url "$WEB_URL" >/dev/null 2>&1 && OPENED=1
elif [ "$PLATFORM" = "macos" ] && command -v open >/dev/null 2>&1; then
  open "$WEB_URL" >/dev/null 2>&1 && OPENED=1
elif [ "$PLATFORM" = "unix" ] && command -v xdg-open >/dev/null 2>&1; then
  xdg-open "$WEB_URL" >/dev/null 2>&1 && OPENED=1
elif [ "$PLATFORM" = "wsl" ] && command -v wslview >/dev/null 2>&1; then
  wslview "$WEB_URL" >/dev/null 2>&1 && OPENED=1
fi
if [ "$OPENED" = "1" ]; then
  echo "[nullpoint] web terminal opened in browser: $WEB_URL"
else
  echo "[nullpoint] open in browser: $WEB_URL"
fi
echo "[nullpoint] CLI version: run nullpoint (same fake toolkit inside the terminal)"
echo "[nullpoint] press Ctrl+C to stop the web server"
wait "$SERVER_PID"
