#!/usr/bin/env bash
# Instala o tema LXQt "windows-classic" e a paleta de cores, mais a variante
# "windows-classic-small-icons" (ícones pequenos no menu Iniciar, sem a faixa
# "Windows XP Professional"), gerada aqui a partir do tema e de
# variants/small-icons.qss.
#
# Instala só no sistema: uma cópia em ~/.local/share/lxqt teria prioridade
# sobre a do sistema e esconderia as atualizações.
#
# Uso:
#   sudo ./install.sh     /usr/share/lxqt/{themes,palettes},
#                         menu Iniciar em /etc/xdg/menus e /usr/share/windows-classic,
#                         pastas do usuário no menu: /etc/xdg/autostart
#
# Para empacotar: DESTDIR=/tmp/pkg ./install.sh --system
# Depois, para ativar no seu usuário: ./apply.sh (veja o README)
set -euo pipefail
cd "$(dirname "$0")"

THEME=windows-classic
if [ "$(id -u)" -ne 0 ] && [ "${1:-}" != "--system" ]; then
    echo "Instale com sudo: sudo $0  (depois, no seu usuário: ./apply.sh)" >&2
    exit 1
fi
BASE="${DESTDIR:-}/usr/share/lxqt"
MENUS="${DESTDIR:-}/etc/xdg/menus"
AUTOSTART="${DESTDIR:-}/etc/xdg/autostart"
SHARE=/usr/share/windows-classic          # caminho final (sem DESTDIR)
DSHARE="${DESTDIR:-}$SHARE"

mkdir -p "$BASE/themes" "$BASE/palettes"
mkdir -p "$BASE/themes/$THEME"
cp -r "$THEME/." "$BASE/themes/$THEME/"
# Variante com ícones pequenos no menu Iniciar: mesmo tema, com os trechos do
# menu trocados no lxqt-panel.qss
SMALL="$BASE/themes/$THEME-small-icons"
mkdir -p "$SMALL"
cp -r "$THEME/." "$SMALL/"
awk -f variants/apply-variant.awk variants/small-icons.qss "$THEME/lxqt-panel.qss" \
    > "$SMALL/lxqt-panel.qss"
install -m644 "palettes/$THEME" "$BASE/palettes/$THEME"

# Menu Iniciar no formato do XP
mkdir -p "$DSHARE/applications" "$DSHARE/desktop-directories" "$MENUS"
install -m755 menu/windows-classic-open-folder menu/windows-classic-user-dirs \
    menu/windows-classic-favorites "$DSHARE/"
# Pastas XDG em Iniciar > Documentos e favoritos no topo: atualizados a cada login
mkdir -p "$AUTOSTART"
for f in menu/autostart/*.desktop; do
    sed "s|@LIBDIR@|$SHARE|g" "$f" > "$AUTOSTART/$(basename "$f")"
done
for f in menu/applications/*.desktop; do
    sed "s|@LIBDIR@|$SHARE|g" "$f" > "$DSHARE/applications/$(basename "$f")"
done
install -m644 menu/desktop-directories/*.directory "$DSHARE/desktop-directories/"
sed -e "s|@APPDIR@|$SHARE/applications|" -e "s|@DIRDIR@|$SHARE/desktop-directories|" \
    menu/windows-classic-applications.menu > "$MENUS/windows-classic-applications.menu"

echo "Tema instalado em:   $BASE/themes/$THEME"
echo "Variante:            $SMALL (ícones pequenos no menu Iniciar)"
echo "Paleta instalada em: $BASE/palettes/$THEME"
echo "Menu Iniciar em:     $MENUS/windows-classic-applications.menu"
