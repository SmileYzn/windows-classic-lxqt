#!/usr/bin/env bash
# Instala o tema Openbox "windows-classic".
#
# Instala só no sistema: uma cópia em ~/.local/share/themes teria prioridade
# sobre a do sistema e esconderia as atualizações.
#
# Uso:
#   sudo ./install.sh       instala em /usr/share/themes
#   ./install.sh --apply    (sem sudo) ativa o tema, as fontes Noto Sans e a
#                           ordem dos botões em ~/.config/openbox/rc.xml, com
#                           backup; não copia arquivos
#   DESTDIR=/raiz/falsa ./install.sh --system
#                           instala os caminhos do sistema numa raiz falsa
set -euo pipefail
cd "$(dirname "$0")"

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
    DEST="${DESTDIR:-}/usr/share/themes"
    mkdir -p "$DEST/windows-classic/openbox-3"
    cp -r windows-classic/openbox-3/. "$DEST/windows-classic/openbox-3/"
    echo "Tema instalado em: $DEST/windows-classic"
    exit 0
fi

if [ "$(id -u)" -eq 0 ]; then
    echo "--apply deve ser executado como usuário comum (sem sudo)." >&2
    exit 1
fi
[ -f /usr/share/themes/windows-classic/openbox-3/themerc ] || \
    echo "Aviso: tema não instalado no sistema; rode antes: sudo $0" >&2

CFG="${XDG_CONFIG_HOME:-$HOME/.config}/openbox"
mkdir -p "$CFG"
# O Openbox lê rc.xml; versões antigas do LXQt usavam lxqt-rc.xml.
[ -f "$CFG/rc.xml" ] || cp /etc/xdg/openbox/rc.xml "$CFG/rc.xml"
for RC in "$CFG/rc.xml" "$CFG/lxqt-rc.xml"; do
[ -f "$RC" ] || continue
cp "$RC" "$RC.bak.$(date +%Y%m%d%H%M%S)"

python3 -I - "$RC" <<'PY'
import sys, xml.etree.ElementTree as ET
NS = "http://openbox.org/3.4/rc"
ET.register_namespace("", NS)
q = lambda t: f"{{{NS}}}{t}"
path = sys.argv[1]
parser = ET.XMLParser(target=ET.TreeBuilder(insert_comments=True))
tree = ET.parse(path, parser)
theme = tree.getroot().find(q("theme"))

def child(parent, tag):
    el = parent.find(q(tag))
    if el is None:
        el = ET.SubElement(parent, q(tag))
    return el

child(theme, "name").text = "windows-classic"
# Ícone, título, minimizar, maximizar, fechar — igual ao Windows
child(theme, "titleLayout").text = "NLIMC"

# Fonte: Noto Sans no lugar da Tahoma do XP: 8 pt normal nos menus, como
# no XP. Exceção no título: 9 pt negrito (no XP, 8). O Openbox calcula a
# altura da barra e dos botões a partir da fonte (botão = altura da fonte
# - 2 px), e só com Noto Sans Bold 9 e o padding.height 1 do themerc a
# barra fica com 18 px e os botões com 14 px, como no XP (a 96 DPI). Com a
# Bold 8 os botões ficariam com 12 px.
fonts = {
    "ActiveWindow": ("Bold", 9), "InactiveWindow": ("Bold", 9),
    "MenuHeader": ("Normal", 8), "MenuItem": ("Normal", 8),
    "ActiveOnScreenDisplay": ("Normal", 8), "InactiveOnScreenDisplay": ("Normal", 8),
}
for place, (weight, size) in fonts.items():
    font = next((f for f in theme.findall(q("font")) if f.get("place") == place), None)
    if font is None:
        font = ET.SubElement(theme, q("font"), place=place)
    child(font, "name").text = "Noto Sans"
    child(font, "size").text = str(size)
    child(font, "weight").text = weight
    child(font, "slant").text = "Normal"

ET.indent(tree, space="  ")
tree.write(path, encoding="UTF-8", xml_declaration=True)
PY
echo "Tema ativado em $RC (backup criado ao lado)."
done

openbox --reconfigure 2>/dev/null || true
