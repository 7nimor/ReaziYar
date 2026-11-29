#!/usr/bin/env bash
set -e
ROOT="$(cd "$(dirname "$0")" && pwd)"
APPDIR="$HOME/.local/share/riaziyar"
BINDIR="$HOME/.local/bin"
DESKTOP_DIR="$HOME/Desktop"
APPS_DIR="$HOME/.local/share/applications"

mkdir -p "$APPDIR" "$BINDIR" "$APPS_DIR"
rsync -a --delete \
  --exclude '.venv' \
  --exclude '.tkdeps' \
  --exclude 'build' \
  --exclude 'dist' \
  --exclude '__pycache__' \
  --exclude '.git' \
  "$ROOT/" "$APPDIR/"

if [ ! -x "$APPDIR/.venv/bin/python" ]; then
  python3 -m venv "$APPDIR/.venv"
  "$APPDIR/.venv/bin/pip" install --upgrade pip
  "$APPDIR/.venv/bin/pip" install -r "$APPDIR/requirements.txt"
fi

cat > "$BINDIR/riaziyar" <<EOF
#!/usr/bin/env bash
cd "$APPDIR"
exec "$APPDIR/.venv/bin/python" "$APPDIR/main.py" "\$@"
EOF
chmod +x "$BINDIR/riaziyar"

ICON="$APPDIR/assets/logo.png"
[ -f "$ICON" ] || ICON="$APPDIR/assets/app.ico"

make_desktop() {
  local target="$1"
  cat > "$target" <<EOF
[Desktop Entry]
Version=1.0
Type=Application
Name=ریاضی‌یار ششم
Name[en]=Riaziyar
Comment=ریاضی پایه ششم
Exec=$BINDIR/riaziyar
Icon=$ICON
Terminal=false
Categories=Education;
StartupNotify=true
EOF
  chmod +x "$target"
}

make_desktop "$APPS_DIR/riaziyar.desktop"
if [ -d "$DESKTOP_DIR" ]; then
  make_desktop "$DESKTOP_DIR/riaziyar.desktop"
elif [ -d "$HOME/دسکتاپ" ]; then
  make_desktop "$HOME/دسکتاپ/riaziyar.desktop"
fi

echo "نصب لینوکس تمام شد."
echo "میانبر روی دسکتاپ و منوی برنامه‌ها ساخته شد."
echo "اجرا: riaziyar"
