#!/usr/bin/env python3
"""Instalador do tema Windows Classic (Windows XP clássico) para LXQt.

Sem argumentos abre o assistente. No terminal:

    python3 Setup/windows-classic-installer.py --list
    python3 Setup/windows-classic-installer.py --install all
    python3 Setup/windows-classic-installer.py --install openbox,cursors
    python3 Setup/windows-classic-installer.py --install all --with-picom --no-panel
    python3 Setup/windows-classic-installer.py --install all --small-icons

Instala só no sistema (decisão do projeto: uma cópia na pasta pessoal teria
prioridade sobre a do sistema e esconderia as atualizações). A cópia roda como
root, com o próprio script chamado de novo pelo pkexec (--root), e usa os
install.sh de cada pasta; a janela nunca roda como root. "Aplicar" ativa cada
parte no usuário atual com os mesmos scripts (--apply, apply.sh), que fazem
backup (*.bak.AAAAMMDDhhmmss) do que alteram. O instalador não remove nada.

Para testar numa raiz falsa, sem pkexec:
    WINDOWS_CLASSIC_DESTDIR=/raiz/falsa python3 Setup/windows-classic-installer.py

Dependências (Arch Linux):
    sudo pacman -S --needed python-gobject gtk3 polkit
"""

import argparse
import atexit
import base64
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
from pathlib import Path

SRC = Path(__file__).resolve().parent.parent   # raiz do projeto (o script fica em Setup/)
NAME = "windows-classic"
# Raiz falsa para testes: a cópia roda sem pkexec, com DESTDIR=... install.sh --system
DESTDIR = os.environ.get("WINDOWS_CLASSIC_DESTDIR", "")
# Ambiente original para os comandos chamados: a janela muda GTK_THEME e XDG_DATA_DIRS só
# para si mesma (veja use_project_theme).
CHILD_ENV = dict(os.environ)

# Componentes na ordem de instalação.
#   root:    script do projeto e argumentos da cópia no sistema (como root)
#   enable:  argumentos extras da cópia quando "Aplicar" está marcado (ativação no sistema)
#   apply:   comando de ativação no usuário (sem root)
#   check:   arquivo que indica que o componente está instalado no sistema
COMPONENTS = {
    "openbox": {
        "label": "Bordas das janelas (Openbox)",
        "root": ["Openbox/install.sh"],
        "apply": ["Openbox/install.sh", "--apply"],
        "check": "/usr/share/themes/windows-classic/openbox-3/themerc",
    },
    "gtk": {
        "label": "Tema GTK 3 e GTK 4",
        "root": ["GTK/install.sh", "--default"],
        "apply": ["GTK/install.sh", "--apply"],
        "check": "/usr/share/themes/windows-classic/gtk-3.0/gtk.css",
    },
    "cursors": {
        "label": "Cursores do Windows XP",
        "root": ["Cursors/install.sh"],
        "apply": ["Cursors/install.sh", "--apply"],
        "check": "/usr/share/icons/windows-classic/cursors",
    },
    "lxqt": {
        "label": "Tema do LXQt, paleta e menu Iniciar",
        "root": ["LXQT/install.sh"],
        "apply": ["LXQT/apply.sh"],
        "check": "/usr/share/lxqt/themes/windows-classic/lxqt-panel.qss",
    },
    "sddm": {
        "label": "Tela de logon (SDDM)",
        "root": ["SDDM/install.sh"],
        "enable": ["--enable"],
        "check": "/usr/share/sddm/themes/windows-classic/Main.qml",
    },
    # Sem arquivos no sistema: só configuram o usuário.
    "panel": {
        "label": "Barra de tarefas do Windows XP (layout do painel)",
        "apply": ["LXQT/apply.sh", "--panel"],
    },
    "picom": {
        "label": "Relevo 3D e sombra dos menus (picom)",
        "apply": ["Extras/Picom/install.sh"],
    },
}
FILE_COMPONENTS = [c for c in COMPONENTS if "root" in COMPONENTS[c]]
SETTINGS_ONLY = [c for c in COMPONENTS if c not in FILE_COMPONENTS]   # sempre aplicados
DEFAULT_OFF = {"picom"}               # desmarcados por padrão
# As duas opções do menu Iniciar: temas do LXQt instalados pelo LXQT/install.sh
MENU_THEMES = {False: "windows-classic", True: "windows-classic-small-icons"}
MENU_COMPONENTS = {"lxqt", "panel"}   # os que ativam o tema (apply.sh)


def run(cmd, env=None):
    return subprocess.run(cmd, capture_output=True, text=True, env=env or CHILD_ENV)


def stream(cmd, log, env=None):
    """Roda um comando e manda cada linha da saída para o log, com recuo."""
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                            env=env or CHILD_ENV, cwd=SRC)
    for line in proc.stdout:
        if line.strip():
            log("  " + line.rstrip())
    return proc.wait()


def check_path(comp):
    check = COMPONENTS[comp].get("check")
    return Path(DESTDIR + check) if check else None


def installed(comp):
    p = check_path(comp)
    return bool(p and p.exists())


# --------------------------------------------------------------------------
# Cópia para o sistema (como root, pelo pkexec)
# --------------------------------------------------------------------------

def install_cmd(comp, enable):
    c = COMPONENTS[comp]
    args = list(c["root"][1:]) + (c.get("enable", []) if enable else [])
    if DESTDIR:
        args.append("--system")
    return ["bash", str(SRC / c["root"][0]), *args]


def root_main(items):
    """Executado pelo pkexec. Só aceita os componentes conhecidos (comp ou comp:enable)."""
    if os.geteuid() != 0 and not DESTDIR:
        sys.exit("--root só pode ser usado pelo pkexec")
    os.umask(0o022)
    reqs = []
    for item in items:
        comp, _, flag = item.partition(":")
        if comp not in FILE_COMPONENTS or flag not in ("", "enable"):
            sys.exit(f"pedido inválido: {item}")
        reqs.append((comp, flag == "enable"))
    env = {"PATH": "/usr/local/sbin:/usr/local/bin:/usr/bin", "LANG": os.environ.get("LANG", "C.UTF-8")}
    if DESTDIR:
        env["DESTDIR"] = DESTDIR

    def log(msg):
        print(msg, flush=True)

    for comp, enable in reqs:
        log(f"{COMPONENTS[comp]['label']}:")
        code = stream(install_cmd(comp, enable), log, env)
        if code:
            sys.exit(f"{COMPONENTS[comp]['root'][0]} falhou (código {code})")


def run_as_root(items, log):
    me = [sys.executable, "-I", str(Path(__file__).resolve()), "--root", *items]
    if DESTDIR:
        cmd = me                                    # teste: raiz falsa, sem root
    elif shutil.which("pkexec"):
        cmd = ["pkexec", *me]
    else:
        raise RuntimeError("pkexec não encontrado (sudo pacman -S --needed polkit)")
    code = stream(cmd, log)
    if code in (126, 127) and not DESTDIR:
        raise RuntimeError("autorização negada ou cancelada")
    if code:
        raise RuntimeError(f"a cópia para o sistema falhou (código {code})")


# --------------------------------------------------------------------------
# Ativação no usuário
# --------------------------------------------------------------------------

def picom_conf():
    base = os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config")
    return Path(base) / "picom" / "picom.conf"


def panel_conf():
    base = os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config")
    return Path(base) / "lxqt" / "panel.conf"


def applied(comp):
    """Configurações só do usuário em uso (para a coluna Situação)."""
    try:
        if comp == "panel":
            return "windows-classic-applications.menu" in panel_conf().read_text()
        if comp == "picom":
            return "windows-classic.glsl" in picom_conf().read_text()
    except OSError:
        pass
    return False


def lxqt_conf():
    base = os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config")
    return Path(base) / "lxqt" / "lxqt.conf"


def small_icons_in_use():
    """A variante de ícones pequenos é o tema atual do LXQt."""
    try:
        return f"theme={MENU_THEMES[True]}" in lxqt_conf().read_text().splitlines()
    except OSError:
        return False


def apply_component(comp, log, small_icons=False):
    if comp == "picom" and not shutil.which("picom"):
        log("  picom não encontrado (sudo pacman -S --needed picom); nada a aplicar")
        return
    cmd = list(COMPONENTS[comp]["apply"])
    if comp in MENU_COMPONENTS and small_icons:
        cmd.append("--small-icons")
    code = stream(["bash", str(SRC / cmd[0]), *cmd[1:]], log)
    if code:
        raise RuntimeError(f"{' '.join(cmd)} falhou (código {code})")


def reload_picom(comps, log):
    """Como o instalar.sh: reabre o picom para o extra valer na hora. O painel do LXQt não é
    reiniciado (decisão do projeto): vale depois de sair e entrar na sessão ou reiniciar."""
    if DESTDIR:
        # Teste numa raiz falsa: o pkill alcançaria o picom da sessão real
        log("  teste (WINDOWS_CLASSIC_DESTDIR): o picom não é reiniciado")
        return
    uid = str(os.getuid())
    if "picom" in comps and shutil.which("picom") and run(["pgrep", "-u", uid, "-x", "picom"]).returncode == 0:
        run(["pkill", "-u", uid, "-x", "picom"])
        subprocess.run(["sleep", "1"])
        subprocess.Popen(["picom", "-b"], env=CHILD_ENV, start_new_session=True,
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        log("  picom reiniciado")


# --------------------------------------------------------------------------
# Instalação (como o usuário)
# --------------------------------------------------------------------------

def do_install(comps, apply, log, progress=lambda f: None, small_icons=False):
    if os.geteuid() == 0:
        raise RuntimeError("não rode o instalador como root: ele pede a senha quando precisa "
                           "e também ativa o tema no seu usuário")
    comps = [c for c in COMPONENTS if c in comps]       # ordem fixa
    files = [c for c in comps if c in FILE_COMPONENTS]
    # Cada componente com comando no usuário e "Aplicar" marcado; os sem arquivos, sempre.
    to_apply = [c for c in comps if "apply" in COMPONENTS[c]
                and (c in apply or c in SETTINGS_ONLY)]
    # apply.sh --panel já faz o que apply.sh faz
    if "panel" in to_apply and "lxqt" in to_apply:
        to_apply.remove("lxqt")
    steps = (1 if files else 0) + len(to_apply) + ("picom" in to_apply)
    done = 0

    if files:
        log("Copiando para o sistema (pkexec)..." if not DESTDIR
            else f"Copiando para a raiz de teste {DESTDIR}...")
        run_as_root([c + (":enable" if c in apply and "enable" in COMPONENTS[c] else "")
                     for c in files], log)
        done += 1
        progress(done / steps)

    for comp in to_apply:
        log(f"Aplicando: {COMPONENTS[comp]['label']}")
        apply_component(comp, log, small_icons)
        done += 1
        progress(done / steps)

    if "picom" in to_apply:
        log("Reiniciando o picom")
        reload_picom(to_apply, log)
    progress(1)
    log("Instalação concluída.")


def status_text(comp):
    if comp == "picom" and not shutil.which("picom"):
        return "picom não encontrado"
    if comp in SETTINGS_ONLY:
        return "aplicado" if applied(comp) else ""
    return "sistema" if installed(comp) else "não instalado"


# --------------------------------------------------------------------------
# Janela: assistente no estilo dos assistentes do Windows XP
# --------------------------------------------------------------------------

TITLE = "Instalação do tema Windows Classic"

DESCRIPTIONS = {
    "openbox": "Barra de título, botões e bordas das janelas do Windows XP clássico no Openbox. "
               "\"Aplicar\" ativa o tema e as fontes no ~/.config/openbox/rc.xml.",
    "gtk": "Janelas, botões, menus e barras de rolagem do Windows XP clássico para os apps "
           "GTK 3 e GTK 4 (libadwaita), com a fonte Noto Sans 8. Também vira o tema GTK "
           "padrão do sistema.",
    "cursors": "Ponteiros do mouse originais do Windows XP, em 32 px como no XP. Valem a partir "
               "do próximo login.",
    "lxqt": "Barra de tarefas, botão Iniciar, menus e dicas do Windows XP, paleta de cores "
            "Clássica, estilo Qt \"Windows\" e fonte Noto Sans 8. O menu Iniciar ganha o "
            "layout do XP, com ícones grandes ou pequenos (escolha na página seguinte).",
    "sddm": "Tela de logon clássica do Windows XP (\"Fazer logon no Windows\"). \"Aplicar\" "
            "torna-a a tela de logon do SDDM; vale no próximo boot.",
    "panel": "Monta o painel do LXQt como a barra de tarefas do XP: Iniciar, Inicialização "
             "rápida, tarefas, área de notificação e relógio, com 30 px. Os outros plugins "
             "saem do painel (o panel.conf ganha um backup).",
    "picom": "Extra opcional: relevo 3D de 2 px nas bordas das janelas e sombra sob os menus, "
             "como no XP. Requer o picom e aceleração 3D (na VM, ative a aceleração 3D).",
}

# Logotipo do assistente: a bandeira do Windows XP (48x48), em PNG embutido para o
# instalador ser um arquivo só.
LOGO_PNG = (
    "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"
    "Z/A/G9oumhx19OAAAAAElFTkSuQmCC"
)

# Faixa branca do topo, como nos assistentes do Windows XP
WIZARD_CSS = b"""
.wc-setup-banner {
  background-color: #ffffff; }
.wc-setup-banner label {
  color: #000000; }
/* Caixas de grupo: so a borda interna (a que tem o titulo), sem a borda de fora */
frame.border-groove {
  border: none;
  border-image: none;
  box-shadow: none;
  padding: 0; }
"""


def use_project_theme():
    """A janela usa sempre o tema GTK do projeto, qualquer que seja o tema do sistema. Um link
    com nome próprio numa pasta temporária, colocada no XDG_DATA_DIRS antes de o GTK iniciar,
    evita que uma cópia já instalada (talvez antiga) seja usada no lugar."""
    tmp = Path(tempfile.mkdtemp(prefix="windows-classic-setup-", dir=os.environ.get("XDG_RUNTIME_DIR")))
    atexit.register(shutil.rmtree, tmp, True)
    (tmp / "themes").mkdir()
    (tmp / "themes" / "windows-classic-setup").symlink_to(SRC / "GTK" / NAME)
    os.environ["XDG_DATA_DIRS"] = f"{tmp}:" + os.environ.get("XDG_DATA_DIRS", "/usr/local/share:/usr/share")
    os.environ["GTK_THEME"] = "windows-classic-setup"


def gui_main():
    use_project_theme()
    import gi
    gi.require_version("Gtk", "3.0")
    gi.require_version("Gdk", "3.0")
    from gi.repository import Gdk, GdkPixbuf, GLib, Gtk, Pango

    def bold(text, size=None):
        lbl = Gtk.Label(xalign=0, wrap=True, max_width_chars=60)
        size_attr = f" size='{size}'" if size else ""
        lbl.set_markup(f"<span weight='bold'{size_attr}>{GLib.markup_escape_text(text)}</span>")
        return lbl

    def text(content):
        return Gtk.Label(label=content, xalign=0, wrap=True, max_width_chars=60)

    def group(label):
        """Caixa com título no estilo das caixas de grupo do XP (borda sulcada, groove)."""
        frame = Gtk.Frame(label=label)
        frame.get_style_context().add_class("border-groove")
        return frame

    def page(title, subtitle=None, big=False):
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        box.pack_start(bold(title, "large" if big else None), False, False, 0)
        if subtitle is not None:
            sub = text(subtitle)
            sub.set_margin_start(0 if big else 12)
            box.pack_start(sub, False, False, 0)
        return box

    class Wizard(Gtk.Window):
        def __init__(self):
            super().__init__(title=TITLE)
            self.set_icon_name("system-software-install")
            self.set_resizable(False)
            self.set_position(Gtk.WindowPosition.CENTER)
            self.busy = False
            self.finished = False

            provider = Gtk.CssProvider()
            provider.load_from_data(WIZARD_CSS)
            Gtk.StyleContext.add_provider_for_screen(
                Gdk.Screen.get_default(), provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)

            dialog = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
            dialog.set_size_request(560, 470)   # fixo: não muda de tamanho entre as páginas
            self.add(dialog)

            # Faixa branca com o título e a bandeira do XP, como nos assistentes do XP
            banner = Gtk.EventBox()
            banner.get_style_context().add_class("wc-setup-banner")
            row = Gtk.Box(spacing=12, margin_start=16, margin_end=16, margin_top=10, margin_bottom=10)
            texts = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2, valign=Gtk.Align.CENTER)
            texts.pack_start(bold("Windows Classic", "large"), False, False, 0)
            texts.pack_start(text("Tema do Windows XP clássico para o LXQt"), False, False, 0)
            row.pack_start(texts, True, True, 0)
            loader = GdkPixbuf.PixbufLoader.new_with_type("png")
            loader.write(base64.b64decode(LOGO_PNG))
            loader.close()
            row.pack_end(Gtk.Image.new_from_pixbuf(loader.get_pixbuf()), False, False, 0)
            banner.add(row)
            dialog.pack_start(banner, False, False, 0)
            dialog.pack_start(Gtk.Separator(), False, False, 0)

            self.stack = Gtk.Stack(transition_type=Gtk.StackTransitionType.NONE)
            for m in ("start", "end", "top", "bottom"):
                getattr(self.stack, f"set_margin_{m}")(16 if m in ("start", "end") else 12)
            dialog.pack_start(self.stack, True, True, 0)
            dialog.pack_start(Gtk.Separator(), False, False, 0)

            buttons = Gtk.Box(spacing=6, margin=8, halign=Gtk.Align.END)
            self.back_btn = Gtk.Button.new_with_mnemonic("< _Voltar")
            self.next_btn = Gtk.Button.new_with_mnemonic("_Avançar >")
            self.cancel_btn = Gtk.Button.new_with_mnemonic("Cancelar")
            for b in (self.back_btn, self.next_btn, self.cancel_btn):
                b.set_size_request(80, -1)
            self.next_btn.set_can_default(True)
            self.back_btn.connect("clicked", lambda _b: self.go(-1))
            self.next_btn.connect("clicked", lambda _b: self.go(+1))
            self.cancel_btn.connect("clicked", lambda _b: self.close())
            buttons.pack_start(self.back_btn, False, False, 0)
            buttons.pack_start(self.next_btn, False, False, 6)
            buttons.pack_start(self.cancel_btn, False, False, 0)
            dialog.pack_start(buttons, False, False, 0)

            self.buffer = Gtk.TextBuffer()
            self.end_mark = self.buffer.create_mark(None, self.buffer.get_end_iter(), False)
            self.views = []

            self.build_welcome()
            self.build_components()
            self.build_menu()
            self.build_ready()
            self.build_progress()
            self.build_finish()
            self.current = "welcome"
            self.connect("delete-event", self.on_delete)
            self.show_page()

        # Páginas -----------------------------------------------------------

        def build_welcome(self):
            box = page("Bem-vindo ao Assistente de instalação do tema Windows Classic", big=True)
            box.pack_start(text(
                "Este assistente instala o visual clássico do Windows XP no LXQt: barra de "
                "tarefas, menu Iniciar, janelas, cursores, aplicativos GTK e tela de logon.\n\n"
                "O tema é instalado para todos os usuários deste computador (em /usr/share), "
                "e a senha de administrador será pedida. Depois, os componentes marcados com "
                "\"Aplicar\" são ativados na sua conta; os arquivos de configuração alterados "
                "ganham um backup.\n\n"
                "Para continuar, clique em Avançar."), False, False, 8)
            self.stack.add_named(box, "welcome")

        def build_components(self):
            self.comp_box = page("Componentes",
                                 "Marque os componentes a instalar. \"Aplicar\" ativa o "
                                 "componente na sua conta logo após a cópia.")
            self.store = Gtk.ListStore(bool, str, bool, bool, str, str)
            view = Gtk.TreeView(model=self.store, headers_visible=True)
            col = Gtk.TreeViewColumn("Componente")
            toggle = Gtk.CellRendererToggle()
            toggle.connect("toggled", self.on_toggle, 0)
            col.pack_start(toggle, False)
            col.add_attribute(toggle, "active", 0)
            label = Gtk.CellRendererText()
            col.pack_start(label, True)
            col.add_attribute(label, "text", 1)
            col.set_expand(True)
            view.append_column(col)
            self.apply_toggle = Gtk.CellRendererToggle()
            self.apply_toggle.connect("toggled", self.on_toggle, 2)
            self.apply_col = Gtk.TreeViewColumn("Aplicar", self.apply_toggle, active=2, visible=3,
                                                sensitive=0, activatable=0)
            view.append_column(self.apply_col)
            view.append_column(Gtk.TreeViewColumn("Situação", Gtk.CellRendererText(), text=4))
            scroll = Gtk.ScrolledWindow(min_content_height=120)
            scroll.set_shadow_type(Gtk.ShadowType.IN)
            scroll.add(view)
            self.comp_box.pack_start(scroll, True, True, 0)

            frame = group("Descrição")
            self.desc = text("")
            self.desc.set_margin_start(8)
            self.desc.set_margin_end(8)
            self.desc.set_margin_bottom(6)
            self.desc.set_size_request(-1, 52)
            self.desc.set_valign(Gtk.Align.START)
            frame.add(self.desc)
            self.comp_box.pack_start(frame, False, False, 0)
            view.get_selection().connect("changed", self.on_select)
            self.comp_view = view
            for comp in COMPONENTS:
                self.store.append([comp not in DEFAULT_OFF, COMPONENTS[comp]["label"],
                                   comp not in SETTINGS_ONLY, comp not in SETTINGS_ONLY,
                                   status_text(comp), comp])
            view.get_selection().select_path(Gtk.TreePath.new_first())
            self.stack.add_named(self.comp_box, "components")

        def build_menu(self):
            box = page("Menu Iniciar", "Escolha a aparência do menu Iniciar, como em \"Personalizar "
                       "o menu Iniciar clássico\" do Windows XP.")
            frame = group("Ícones do menu Iniciar")
            inner = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4, border_width=8)
            self.menu_large = Gtk.RadioButton.new_with_mnemonic(
                None, "Ícones _grandes, com a faixa \"Windows XP Professional\"")
            self.menu_small = Gtk.RadioButton.new_with_mnemonic_from_widget(
                self.menu_large, "Ícones _pequenos, sem a faixa")
            notes = {self.menu_large: "Padrão do XP: ícones de 32 px e itens altos no primeiro "
                                      "nível do menu.",
                     self.menu_small: "Como \"Mostrar ícones pequenos no menu Iniciar\": ícones "
                                      "de 16 px, iguais aos dos submenus. O menu fica mais baixo "
                                      "e mais estreito."}
            for radio in (self.menu_large, self.menu_small):
                inner.pack_start(radio, False, False, 0)
                note = text(notes[radio])
                note.set_margin_start(24)
                note.set_margin_bottom(6)
                inner.pack_start(note, False, False, 0)
            self.menu_small.set_active(small_icons_in_use())
            frame.add(inner)
            box.pack_start(frame, False, False, 4)
            box.pack_start(text("Para trocar depois: Configurações do LXQt → Aparência → Tema do "
                                "LXQt (windows-classic ou windows-classic-small-icons)."),
                           False, False, 4)
            self.stack.add_named(box, "menu")

        def menu_applies(self):
            """A página do menu só aparece se o tema do LXQt for ativado."""
            sel, apply = set(self.selected()), set(self.selected(2))
            return "panel" in sel or ("lxqt" in sel and "lxqt" in apply)

        def build_ready(self):
            self.ready_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
            self.ready_title = bold("Pronto para instalar")
            self.ready_text = text("O assistente vai instalar para todos os usuários (/usr/share):")
            self.ready_list = text("")
            self.ready_list.set_margin_start(16)
            self.ready_warn = text("")
            for w in (self.ready_title, self.ready_text, self.ready_list, self.ready_warn):
                self.ready_box.pack_start(w, False, False, 0)
            self.stack.add_named(self.ready_box, "ready")

        def log_view(self):
            view = Gtk.TextView(buffer=self.buffer, editable=False, cursor_visible=False,
                                wrap_mode=Gtk.WrapMode.WORD_CHAR)
            scroll = Gtk.ScrolledWindow(min_content_height=110)
            scroll.set_shadow_type(Gtk.ShadowType.IN)
            scroll.add(view)
            self.views.append(view)
            return scroll

        def build_progress(self):
            self.progress_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
            self.progress_box.pack_start(bold("Instalando o tema Windows Classic"), False, False, 0)
            self.status = text("Preparando...")
            self.status.set_ellipsize(Pango.EllipsizeMode.END)
            self.status.set_line_wrap(False)
            self.progress_box.pack_start(self.status, False, False, 8)
            self.progress = Gtk.ProgressBar()
            self.progress_box.pack_start(self.progress, False, False, 0)
            exp = Gtk.Expander(label="_Detalhes", use_underline=True)
            exp.add(self.log_view())
            self.progress_box.pack_start(exp, True, True, 8)
            self.stack.add_named(self.progress_box, "progress")

        def build_finish(self):
            self.finish_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
            self.finish_title = bold("", "large")
            self.finish_text = text("")
            self.finish_box.pack_start(self.finish_title, False, False, 0)
            self.finish_box.pack_start(self.finish_text, False, False, 8)
            # Como no Setup do Windows: reiniciar agora ou depois.
            self.reboot_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
            self.reboot_now = Gtk.RadioButton.new_with_mnemonic(
                None, "_Sim, desejo reiniciar o computador agora.")
            self.reboot_later = Gtk.RadioButton.new_with_mnemonic_from_widget(
                self.reboot_now, "_Não, reiniciarei o computador mais tarde.")
            self.reboot_later.set_active(True)
            for w in (self.reboot_now, self.reboot_later):
                self.reboot_box.pack_start(w, False, False, 0)
            self.finish_box.pack_start(self.reboot_box, False, False, 0)
            self.finish_exp = Gtk.Expander(label="_Detalhes", use_underline=True)
            self.finish_exp.add(self.log_view())
            self.finish_box.pack_start(self.finish_exp, True, True, 0)
            self.stack.add_named(self.finish_box, "finish")

        # Estado ------------------------------------------------------------

        def selected(self, col=0):
            return [row[5] for row in self.store if row[col]]

        def pages(self):
            seq = ["welcome", "components", "menu", "ready", "progress", "finish"]
            return seq if self.menu_applies() else [n for n in seq if n != "menu"]

        def on_toggle(self, _cell, path, col):
            self.store[path][col] = not self.store[path][col]
            self.update_buttons()

        def on_select(self, selection):
            model, it = selection.get_selected()
            if it:
                self.desc.set_text(DESCRIPTIONS.get(model[it][5], ""))

        def fill_ready(self):
            comps = self.selected()
            apply = set(self.selected(2))
            lines = [f"•  {COMPONENTS[c]['label']}"
                     + ("  (aplicar)" if c in apply and c not in SETTINGS_ONLY else "") for c in comps]
            if self.menu_applies():
                lines.append("•  Menu Iniciar com ícones "
                             + ("pequenos" if self.menu_small.get_active() else "grandes"))
            self.ready_list.set_text("\n".join(lines))
            warn = []
            if "panel" in comps:
                warn.append("O layout do painel do LXQt será trocado pelo da barra de tarefas "
                            "do XP (o panel.conf atual ganha um backup).")
            if "sddm" in apply and "sddm" in comps:
                warn.append("A tela de logon muda no próximo boot.")
            if any(c in FILE_COMPONENTS for c in comps):
                warn.append("Será pedida a senha de administrador.")
            warn.append("Clique em Instalar para começar, ou em Voltar para rever as opções.")
            self.ready_warn.set_text("\n\n".join(warn))

        # Navegação ---------------------------------------------------------

        def show_page(self):
            self.stack.set_visible_child_name(self.current)
            self.update_buttons()

        def update_buttons(self):
            name = self.current
            self.back_btn.set_sensitive(name in ("components", "menu", "ready"))
            self.cancel_btn.set_sensitive(name not in ("progress", "finish"))
            ok = name != "progress"
            if name == "components":
                ok = bool(self.selected())
            self.next_btn.set_sensitive(ok)
            label = {"ready": "_Instalar", "finish": "_Concluir"}.get(name, "_Avançar >")
            self.next_btn.set_label(label)
            self.next_btn.grab_default()

        def go(self, step):
            name = self.current
            if name == "finish":
                if self.reboot_box.get_visible() and self.reboot_now.get_active():
                    subprocess.Popen(["systemctl", "reboot"], env=CHILD_ENV, start_new_session=True)
                self.destroy()
                return
            seq = self.pages()
            self.current = seq[seq.index(name) + step]
            if self.current == "ready":
                self.fill_ready()
            self.show_page()
            if self.current == "progress":
                self.start()

        def on_delete(self, *_):
            if self.busy:
                return True
            if self.finished or self.current == "finish":
                return False
            d = Gtk.MessageDialog(transient_for=self, modal=True, message_type=Gtk.MessageType.QUESTION,
                                  buttons=Gtk.ButtonsType.YES_NO, text=TITLE,
                                  secondary_text="Tem certeza de que deseja cancelar a instalação?")
            ok = d.run() == Gtk.ResponseType.YES
            d.destroy()
            return not ok

        # Execução ----------------------------------------------------------

        def log(self, msg):
            def add():
                self.buffer.insert(self.buffer.get_end_iter(), msg + "\n")
                for v in self.views:
                    v.scroll_mark_onscreen(self.end_mark)
                if msg and not msg.startswith(" "):
                    self.status.set_text(msg)
            GLib.idle_add(add)

        def set_progress(self, fraction):
            GLib.idle_add(self.progress.set_fraction, fraction)

        def start(self):
            comps, apply = self.selected(), self.selected(2)
            small = self.menu_small.get_active()
            self.busy = True
            self.update_buttons()

            def work():
                try:
                    do_install(comps, apply, self.log, self.set_progress, small)
                    error = None
                except Exception as e:  # mostra qualquer falha na página final
                    self.log(f"ERRO: {e}")
                    error = str(e)
                GLib.idle_add(self.done, error)

            threading.Thread(target=work, daemon=True).start()

        def done(self, error):
            self.busy = False
            self.finished = True
            if error:
                self.finish_title.set_markup("<span weight='bold' size='large'>"
                                             "O assistente não foi concluído</span>")
                self.finish_text.set_text(f"Ocorreu um erro: {error}\n\nVeja os detalhes abaixo. "
                                          "Nenhuma configuração foi aplicada depois do erro.")
                self.finish_exp.set_expanded(True)
                self.reboot_box.hide()
            else:
                self.finish_title.set_markup("<span weight='bold' size='large'>Concluindo o Assistente "
                                             "de instalação do tema Windows Classic</span>")
                self.finish_text.set_text(
                    "O tema Windows Classic foi instalado com êxito.\n\n"
                    "O painel, os cursores e os apps GTK mudam depois de sair e entrar de novo "
                    "na sessão. Alguns aplicativos abertos só mudam depois de reabertos.\n\n"
                    "Para ver todas as mudanças, reinicie o computador. "
                    "Para fechar o assistente, clique em Concluir.")
                self.reboot_box.show_all()
            self.current = "finish"
            self.show_page()

    win = Wizard()
    win.connect("destroy", Gtk.main_quit)
    # Encerrar por sinal (Ctrl+C, kill) também sai pelo laço do GTK, para o atexit apagar a
    # pasta temporária do tema. GLibUnix.signal_add só existe no GLib 2.84+.
    signal_add = None
    try:
        gi.require_version("GLibUnix", "2.0")
        from gi.repository import GLibUnix
        signal_add = getattr(GLibUnix, "signal_add", None)
    except (ValueError, ImportError):
        pass
    if signal_add is None:
        signal_add = GLib.unix_signal_add
    for sig in (signal.SIGINT, signal.SIGTERM):
        signal_add(GLib.PRIORITY_DEFAULT, sig, Gtk.main_quit)
    win.show_all()
    Gtk.main()


# --------------------------------------------------------------------------

def parse_list(value):
    if value == "all":
        return [c for c in COMPONENTS if c not in DEFAULT_OFF]
    comps = [c.strip() for c in value.split(",") if c.strip()]
    bad = [c for c in comps if c not in COMPONENTS]
    if bad:
        raise argparse.ArgumentTypeError(f"componente desconhecido: {', '.join(bad)}"
                                          f" (use: {', '.join(COMPONENTS)})")
    return comps


def main():
    ap = argparse.ArgumentParser(description="Instalador do tema Windows Classic para LXQt "
                                             "(instala no sistema, pede a senha pelo pkexec).")
    ap.add_argument("--list", action="store_true", help="lista os componentes e a situação de cada um")
    ap.add_argument("--install", type=parse_list, metavar="LISTA",
                    help=f"'all' ou componentes separados por vírgula: {','.join(COMPONENTS)}")
    ap.add_argument("--no-apply", action="store_true",
                    help="só copia para o sistema, não ativa na sua conta")
    ap.add_argument("--no-panel", action="store_true", help="não troca o layout do painel")
    ap.add_argument("--with-picom", action="store_true",
                    help="também aplica o extra do picom (relevo 3D e sombra dos menus)")
    ap.add_argument("--small-icons", action="store_true",
                    help="menu Iniciar com ícones pequenos, sem a faixa (tema windows-classic-small-icons)")
    ap.add_argument("--root", nargs="+", help=argparse.SUPPRESS)
    args = ap.parse_args()

    if args.root:
        root_main(args.root)
        return

    try:
        if args.list:
            for comp in COMPONENTS:
                print(f"{comp:8} {COMPONENTS[comp]['label']:52} {status_text(comp)}")
        elif args.install:
            comps = list(args.install)
            if args.with_picom and "picom" not in comps:
                comps.append("picom")
            if args.no_panel and "panel" in comps:
                comps.remove("panel")
            if args.no_apply:
                comps = [c for c in comps if c in FILE_COMPONENTS]
            apply = [] if args.no_apply else comps
            do_install(comps, apply, print, small_icons=args.small_icons)
        elif os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY"):
            gui_main()
        else:
            ap.print_help()
    except (RuntimeError, OSError) as e:
        sys.exit(f"Erro: {e}")


if __name__ == "__main__":
    main()
