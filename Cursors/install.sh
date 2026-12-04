#!/usr/bin/env bash
# Instala o tema de cursores "windows-classic".
#
# Instala só no sistema: uma cópia em ~/.local/share/icons teria prioridade
# sobre a do sistema e esconderia as atualizações.
#
# Uso:
#   sudo ./install.sh       instala em /usr/share/icons
#   ./install.sh --apply    (sem sudo) ativa no LXQt, tamanho 32 como no XP;
#                           não copia arquivos; vale a partir do próximo login
#   DESTDIR=/raiz/falsa ./install.sh --system
#                           instala os caminhos do sistema numa raiz falsa
set -euo pipefail
cd "$(dirname "$0")"

THEME=windows-classic
SIZE=32
APPLY=0
SYSTEM=0
[ "$(id -u)" -eq 0 ] && SYSTEM=1
for arg in "$@"; do
    case $arg in
        --apply) APPLY=1 ;;
        --system) SYSTEM=1 ;;
        *) echo "Opção desconhecida: $arg" >&2; exit 1 ;;
    esac
done

if [ "$APPLY" -eq 0 ]; then
    if [ "$SYSTEM" -eq 0 ]; then
        echo "Instale com sudo: sudo $0  (para ativar no seu usuário: $0 --apply)" >&2
        exit 1
    fi
    DEST="${DESTDIR:-}/usr/share/icons"
    mkdir -p "$DEST/$THEME/cursors"
    cp -af "$THEME/cursors/." "$DEST/$THEME/cursors/"
    cp -a "$THEME/index.theme" "$DEST/$THEME/"
    echo "Cursores instalados em: $DEST/$THEME"
    exit 0
fi

if [ "$(id -u)" -eq 0 ]; then
    echo "--apply deve ser executado como usuário comum (sem sudo)." >&2
    exit 1
fi
[ -d "/usr/share/icons/$THEME/cursors" ] || \
    echo "Aviso: cursores não instalados no sistema; rode antes: sudo $0" >&2

CFG="${XDG_CONFIG_HOME:-$HOME/.config}"

# LXQt: [Mouse] cursor_theme / cursor_size em session.conf
mkdir -p "$CFG/lxqt"
python3 -I - "$CFG/lxqt/session.conf" "$THEME" "$SIZE" <<'PY'
import os, re, sys
path, theme, size = sys.argv[1:4]
text = open(path).read() if os.path.exists(path) else ""
values = {"cursor_theme": theme, "cursor_size": size}
m = re.search(r"(?m)^\[Mouse\][ \t]*\n", text)
if m is None:
    text = text.rstrip("\n") + ("\n\n" if text else "") + "[Mouse]\n" + \
        "".join(f"{k}={v}\n" for k, v in values.items())
else:
    end = re.search(r"(?m)^\[", text[m.end():])
    end = m.end() + end.start() if end else len(text)
    lines = text[m.end():end].strip("\n").splitlines()
    for k, v in values.items():
        idx = [i for i, l in enumerate(lines) if re.match(rf"{k}[ \t]*=", l)]
        if idx:
            lines[idx[0]] = f"{k}={v}"
        else:
            lines.append(f"{k}={v}")
    body = "\n".join(lines) + "\n" + ("\n" if end < len(text) else "")
    text = text[:m.end()] + body + text[end:]
open(path, "w").write(text)
PY

# Tema padrão do X11 (apps fora do LXQt e a janela raiz)
mkdir -p "$HOME/.icons/default"
printf '[Icon Theme]\nInherits=%s\n' "$THEME" > "$HOME/.icons/default/index.theme"

echo "Cursor ativado (tema $THEME, tamanho $SIZE). Faça logout/login para aplicar."
