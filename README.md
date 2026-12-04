# Windows Classic para LXQt

Tema completo para o **LXQt** que reproduz o tema **Clássico do Windows XP**: janelas, barra de tarefas, menu Iniciar, cursores e tela de logon.

![Barra de tarefas](LXQT/windows-classic/preview.png)

Os recursos (cores, medidas, imagens e cursores) foram tirados da mídia de instalação do **Windows XP Professional SP3**, quase sempre dos arquivos `.INF` e das DLLs da pasta `I386`. Cada componente tem um `build.sh` para gerar tudo de novo a partir da sua própria ISO. A fonte é a **Noto Sans** do sistema (pacote `noto-fonts`); nenhuma fonte da Microsoft é usada.

## Componentes

| Pasta | O que é | Situação |
|---|---|---|
| [`Openbox`](Openbox) | Tema de janelas: barra de título em degradê, botões do Classic, moldura de 4 px | ✅ |
| [`Cursors`](Cursors) | Cursores padrão do XP (32 e 64 px) | ✅ |
| [`GTK`](GTK) | Tema GTK 3 e GTK 4/libadwaita com as cores do Clássico do XP (apps GTK iguais aos Qt) | ✅ |
| [`LXQT`](LXQT) | Painel, botão e menu Iniciar do XP, Executar, notificações e paleta de cores | ✅ |
| [`Extras/Picom`](Extras/Picom) | Opcional: relevo 3D de 2 px nas janelas e sombra dos menus, via picom | ✅ |
| [`SDDM`](SDDM) | Tela de logon clássica do XP ("Fazer logon no Windows") | ✅ |
| `Setup` | Assistente de instalação (`windows-classic-installer.py`) | ✅ |

## Instalação

Requisitos no Arch Linux:

```bash
sudo pacman -S --needed lxqt openbox noto-fonts
```

Pelo assistente, no estilo dos assistentes do Windows XP (rode sem sudo; a
senha de administrador é pedida pelo `pkexec`):

```bash
sudo pacman -S --needed python-gobject gtk3 polkit
python3 Setup/windows-classic-installer.py
```

Ele instala só no sistema (`/usr/share`, `/etc/xdg`), com os `install.sh` de
cada pasta, e ativa na sua conta os componentes marcados em "Aplicar" (com
backup do que altera). Não remove nada. Componentes: bordas do Openbox, tema
GTK, cursores, tema do LXQt e menu Iniciar, tela de logon, layout do painel e,
desmarcado por padrão, o extra do picom. Uma página escolhe o menu Iniciar:
ícones grandes com a faixa "Windows XP Professional" ou ícones pequenos
(tema `windows-classic-small-icons`). No fim, oferece reiniciar o
computador: o painel muda depois de sair e entrar de novo na sessão ou
reiniciar. No terminal:

```bash
python3 Setup/windows-classic-installer.py --list
python3 Setup/windows-classic-installer.py --install all
python3 Setup/windows-classic-installer.py --install all --with-picom --no-panel
python3 Setup/windows-classic-installer.py --install all --small-icons
python3 Setup/windows-classic-installer.py --install openbox,cursors --no-apply
```

Ou tudo de uma vez pelo shell (instala no sistema e ativa no seu usuário; depois, saia e entre na sessão):

```bash
./instalar.sh              # rode sem sudo; a senha é pedida uma vez
./instalar.sh --picom      # idem, com o extra do picom
./instalar.sh --simular    # só mostra os comandos
./instalar.sh --icones-pequenos  # menu Iniciar com ícones pequenos, sem a faixa
./instalar.sh --help       # outras opções (--sem-sddm, --sem-painel)
```

Ou, componente por componente, no sistema:

```bash
sudo Openbox/install.sh
sudo Cursors/install.sh
sudo LXQT/install.sh
sudo GTK/install.sh
sudo SDDM/install.sh --enable   # tela de logon (vale no próximo boot)
```

Os `install.sh` só instalam no sistema (com `sudo`). Uma cópia na sua pasta (`~/.local/share/...`) teria prioridade sobre a do sistema e esconderia as atualizações; o `--apply` só ativa, sem copiar arquivos.

Ativação no seu usuário, sem sudo (cada script faz backup do que altera):

```bash
Openbox/install.sh --apply     # tema, fonte e ordem dos botões no ~/.config/openbox/rc.xml
Cursors/install.sh --apply     # cursor no LXQt (vale no próximo login)
LXQT/apply.sh --panel          # tema, paleta, estilo Windows e painel no layout do XP
                               # (+ --small-icons: menu Iniciar com ícones pequenos)
GTK/install.sh --apply         # tema GTK 3 e GTK 4/libadwaita

Extras/Picom/install.sh        # opcional, requer picom e aceleração 3D
```

Também dá para ativar à mão em **Configurações do LXQt → Aparência**: tema "windows-classic", estilo dos widgets "Windows", paleta "windows-classic", estilo GTK 3 "windows-classic" e tema do Openbox "windows-classic". Os apps GTK 4/libadwaita só pegam o tema pelo `GTK/install.sh --apply`.

Cada pasta tem um `README.md` com os detalhes, a origem de cada recurso e as limitações conhecidas.

## Gerar de novo a partir da ISO

Com a pasta `I386` da mídia do Windows XP:

```bash
Openbox/build.sh                        # glifos dos botões (pixel art, não usa a ISO)
Cursors/build.sh /caminho/para/I386
LXQT/build.sh    /caminho/para/I386
SDDM/build.sh    /caminho/para/I386
GTK/build.sh     /caminho/para/I386
```

## Referências

- [pixelocdguy/windows-classic](https://github.com/pixelocdguy/windows-classic): tema semelhante para LXQt, usado como ponto de partida para algumas ideias do painel.
- [smileyzn/win2k](https://github.com/smileyzn/win2k): tema Windows 2000 para XFCE; base dos cursores e do tema GTK (que por sua vez vem do [Chicago95](https://github.com/grassmunk/Chicago95)).

## Aviso

Windows, Windows XP e as imagens e cursores incluídos são marcas e obras da Microsoft Corporation. Este projeto não tem relação com a Microsoft.
