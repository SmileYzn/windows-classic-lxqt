## Windows Classic Theme para LXQT

# Sobre
Vou criar nessa pasta um tema completo para LXQT:
O tema deverá ser idêntico ao possível ao Tema clássico do windows XP.
Mas ao mesmo tempo é sábio que não é possível por regra ter exatamente o mesmo resultado.

Responder sempre em português do Brasil. Comentários de scripts e READMEs também em pt-BR.

# De onde tirar os recursos
Há uma pasta que você deve me perguntar onde está:
- Ela contém os arquivos da ISO de instalação do Windows XP (Professional SP3, pasta `I386`);
- Todos os recursos devem ser tirados de lá
- O caminho muda de máquina para máquina: pergunte antes de rodar qualquer `build.sh`.

Fontes de informação que já usamos na `I386`:
- `HIVEDEF.INF`: cores do esquema Clássico (`Control Panel\Colors`) e medidas (`WindowMetrics`);
- `EXPLORER.EX_`: bandeira do botão Iniciar (bitmap 176) e faixa "Windows XP Professional" (bitmap 167);
- `USER32.DL_` e `OLE32.DL_`: cursores; `USER32.DL_` também tem os ícones de mensagem (101 aviso, 103 erro, 104 informação);
- `SHELL32.DL_`: marca do Explorer do XP no Thunar (bitmap 240, 50 quadros de 22x22, bandeira em fundo branco; a da `BROWSEUI.DL_` é a do Windows 2000);
- `MSGINA.DL_`: tela de logon (bitmaps 101/107 faixas, 103 barra; diálogos 1500 logon, 2200 desligar, 2507 falha).
Arquivos `*.XX_` são CAB: extrair com `cabextract`. Recursos de `.exe`/`.dll`: `7z x arquivo '.rsrc/...'`.

# Componentes
- O estilo do QT (Nas configurações do LXQT) já possui a variante Windows Clássico; o estilo Qt "Windows" já desenha botões e botões da barra de tarefas no padrão Clássico;
- Um tema de cursores;
- Um tema de janelas para o openbox;
- Um tema para o ambiente LXQT;
- Sem pacote de ícones próprio, por decisão do usuário (muito custoso para manter por agora): o tema usa qualquer tema de ícones instalado e nenhum componente depende de ícones;
- Sem papéis de parede e sem sons próprios, por decisão do usuário: o LXQt usa o fundo e os sons que o usuário escolher;
- Fonte do tema: Noto Sans do sistema (pacote `noto-fonts`), sem pasta própria, nos tamanhos do XP (veja "Decisões já tomadas"). Não usamos as fontes da Microsoft (nem Tahoma, MS Sans Serif ou Marlett);
- Um tema GTK (`GTK/`): base no GTK 3 e GTK 4 do projeto irmão `windows-classic-xfce` (mesclagem de 3 vias com o win2k como ancestral), mais os ajustes deste projeto. Sem GTK 2 (o `gtk2` saiu dos repositórios do Arch; decisão do usuário);
- O picom é um extra opcional (`Extras/Picom`): o tema do Openbox não pode depender dele.

# Caminhos
As pastas no projeto:

1. Openbox -> Tema para openbox
2. Cursors -> Tema de cursores
3. LXQT -> Tema do LXQT
4. SDDM -> Tema para o SDDM Login Manager

Fora da numeração: `GTK` (temas GTK 3 e GTK 4/libadwaita) e `Extras/Picom`.

Os passos do projeto serão do 1 ao 4.

## Estado atual
- **Os 4 passos estão prontos e publicados no GitHub**, mais `GTK` e `Extras/Picom`.
- Passo 4 (SDDM): tema QML próprio (Qt 6, SDDM 0.21), sem QtQuick.Controls. O `install.sh --enable` também liga o `SDDM/windows-classic-xsetup` (`[X11] DisplayCommand`), que aplica na tela de logon a resolução salva no LXQt e o cursor do fundo. Aguardando o teste do usuário depois de um boot.
- GTK 3 e GTK 4 prontos (`GTK/windows-classic/gtk-3.0` e `gtk-4.0`).
- `instalar.sh` (raiz) instala tudo no sistema com `sudo`, ativa no usuário e reinicia o picom (com `--picom`). Opções: `--picom`, `--sem-sddm`, `--sem-painel`, `--simular` (só mostra os comandos). `Setup/windows-classic-installer.py`: assistente GTK no estilo do XP (base: o instalador do projeto irmão `windows-classic-xfce`), só instala no sistema (pkexec chama os `install.sh`) e aplica no usuário (`--apply`/`apply.sh`); sem remoção. Teste numa raiz falsa com `WINDOWS_CLASSIC_DESTDIR=...` (sem pkexec e sem reiniciar o picom da sessão real). Ao criar um componente novo, acrescente-o no `instalar.sh`, no `COMPONENTS` do instalador e no README principal.
- Cada pasta tem um `README.md` com a origem de cada recurso e as limitações. Leia o da pasta antes de mexer nela.
- Próximos passos: nenhum pendente. Ajustes vêm dos testes do usuário na máquina dele (VM VirtualBox com Arch, LXQt 2.5, Openbox, SDDM em X11).

## Decisões já tomadas
- **Nome de todos os pacotes do tema: `windows-classic`, sem espaços.** Vale para pastas instaladas (`themes/`, `icons/`, `sddm/themes/`, `lxqt/themes/`, `lxqt/palettes/`, `/usr/share/windows-classic`) e para o `Name=` dos `index.theme`/`metadata.desktop`. Arquivos de configuração e entradas de menu seguem em minúsculas (`windows-classic.glsl`, `windows-classic-*.desktop`).
- Cursores e imagens do menu Iniciar ficam no repositório (decisão do usuário), com o aviso de marcas da Microsoft no README principal.
- **Tamanhos de fonte do XP, sempre (decisão do usuário), em todo tema GTK e do LXQt, com a Noto Sans no lugar da Tahoma:** ícones, menus, caixas de diálogo, dicas (tooltips) e texto de janela em 8 pt normal; barra de título ativa e inativa em 8 pt negrito (exceto no Openbox, abaixo); título de paleta em 8 pt normal. Medidas em px valem a 96 DPI (o Xvfb usa 100 DPI se não receber `-dpi 96`).
- Openbox: título em Noto Sans Bold 9 + `padding.height: 1`, para a barra ter 18 px e os botões 14 px, como no XP. **Única exceção aos tamanhos de fonte do XP (decisão do usuário):** a barra e os botões iguais aos do XP valem mais que a fonte; com Bold 8 os botões ficariam com 12 px (o Openbox faz o botão 2 px menor que a fonte). Glifos dos botões em pixel art no `Openbox/build.sh` (não usa a Marlett).
- Cursores: base do projeto win2k (os cursores do XP são idênticos aos do Windows 2000).
- LXQt: o menu do XP é o `mainmenu` (menu em cascata), com o arquivo `LXQT/menu/windows-classic-applications.menu`. Em Documentos, "Meus documentos" abre a pasta pessoal; depois do separador, as pastas XDG do usuário com o nome real, geradas por `windows-classic-user-dirs` (autostart e `apply.sh`). No topo, no lugar dos atalhos fixados do XP, os favoritos do LXQt (`favorites\N\desktopFile` do fancymenu no `panel.conf`; vazio → atalhos da Inicialização rápida), copiados por `windows-classic-favorites` para `windows-classic-fav-NN.desktop` (a ordem vem do número, listado no `Layout`), com o nome genérico (`GenericName` traduzido; sem tradução, o nome do aplicativo). O `fancymenu` só recebe o botão Iniciar igual. Duas opções de menu (decisão do usuário), como no "Personalizar menu Iniciar clássico" do XP: `windows-classic` (ícones grandes e faixa) e `windows-classic-small-icons` (ícones pequenos, sem faixa). A variante é gerada pelo `LXQT/install.sh`: trechos marcados com `/* [nome] */` no `lxqt-panel.qss` trocados pelos de `LXQT/variants/small-icons.qss` (`apply-variant.awk`). Opções: `apply.sh --small-icons`, `instalar.sh --icones-pequenos`, página "Menu Iniciar" no assistente (`--small-icons` no terminal).
- Botão Iniciar: 59x22 px, medido num print do XP.
- Barra de tarefas (print do XP a 1024x768, `panelSize 30`): botões de 22 px de altura a 4 px do topo do painel (2 de relevo + 2) e 4 px da base; Inicialização rápida em botões de 23x22 colados, 1 px mais baixos, a 5 px do Iniciar, com o `showdesktop` como primeiro botão; tarefas de 160 px (`buttonWidth 163`) com 3 px entre elas; caixa da bandeja de 24 px de altura, 2 px da borda direita, texto do relógio a 7 px da borda.
- SDDM: reproduz o logon clássico (diálogo 1500 do msgina), não a tela de boas-vindas do Luna. "Fazer logon em:" (Opções >>) escolhe a sessão. Fundo `#3A6EA5`.
- GTK: mesmas cores da paleta Qt. ButtonDkShadow `#404040` (`@border_dark`), WindowFrame `#000000` (`@window_frame`, moldura do botão padrão e foco). A calha da barra de rolagem é xadrez branco/`#D4D0C8`. O tema fica em `themes/windows-classic`, junto do `openbox-3`: o `install.sh` de cada um só troca as próprias subpastas.
- Sombra dos menus (picom): `shadow-radius 4`, `offset -2,-2`, `opacity 0.5`, medida num print do XP. Só em menus opacos (`!argb`): Firefox/Chromium/Electron desenham a própria sombra numa margem transparente.
- GTK 4: barra de título CSD de 18 px com botões 16x14 e os glifos do Openbox (`titlebutton-*.png`). Apps libadwaita só pegam o tema pelo `@import` em `~/.config/gtk-4.0/gtk.css` (`GTK/install.sh --apply`).
- **Licenças: o usuário não vai definir nenhuma até o fim do projeto.** Não adicione arquivos `LICENSE` nem seções de licença nos READMEs; os créditos de origem (win2k, Chicago95) ficam.

# Como trabalhar
- **Instalação para testes é no sistema e quem roda é o usuário.** Ao terminar uma tarefa, mostre os comandos (`sudo .../install.sh` e, se houver, o passo de ativação no usuário). Não instale nada no sistema nem na conta do usuário por conta própria.
- Os instaladores só instalam: nada de comandos para remover arquivos ou temas antigos (decisão do usuário). As cópias sobrescrevem no lugar (`cp -r origem/. destino/`, `ln -sfn`), então reinstalar não cria pastas aninhadas.
- **Todo `install.sh` instala só no sistema (decisão do usuário):** `sudo` (caminhos do sistema) ou `DESTDIR=... ./install.sh --system` para testar numa raiz falsa; sem `sudo` e sem `--system`, recusa. Nada de instalar em `~/.local/share`: a cópia do usuário tem prioridade e esconde as atualizações do sistema. O `--apply` (sem sudo) só ativa no usuário, sem copiar arquivos. Para testar no Xvfb, instale com `DESTDIR` no scratchpad e aponte `XDG_DATA_DIRS`/`XDG_CONFIG_DIRS` para a raiz falsa.
- Scripts que alteram configuração do usuário fazem backup (`*.bak.AAAAMMDDhhmmss`) e mexem só nas chaves do tema.
- **Nunca capturar a tela real do usuário** (DISPLAY=:0). Testes visuais só em X isolado: `Xvfb :99` + `HOME`/`XDG_CONFIG_HOME`/`XDG_DATA_HOME` falsos no scratchpad + `dbus-run-session`, com `openbox`, `lxqt-panel`, `xterm`, `xdotool` e captura com `xwd -root | magick xwd:- saida.png`. Se precisar ver a sessão real (GPU, picom), peça ao usuário.
- Ao comparar com o XP, peça um print ao usuário e meça pixel a pixel (`magick ... txt:-`).
- Projeto de referência do usuário: https://github.com/smileyzn/win2k (tema Windows 2000 para XFCE). É a base preferida para copiar soluções.

## Armadilhas conhecidas
- **lxqt-panel 2.x**: toda seção de plugin no `panel.conf` precisa de `type=` (ex.: `type=mainmenu`); sem isso o plugin não carrega e não aparece erro. O padrão do sistema fica em `/etc/xdg/lxqt/panel.conf`.
- **Reiniciar o lxqt-panel**: `pkill lxqt-panel` não faz o painel voltar (ele trata o SIGTERM e sai com código 0, e o lxqt-session só reabre módulos que terminam com erro). **Decisão do usuário: nem os scripts nem o instalador reiniciam o painel**; ele muda depois de sair e entrar na sessão ou reiniciar o computador. Nunca sugira `pkill lxqt-panel`. (Para testar numa sessão completa no Xephyr: `startlxqt` com `window_manager=openbox` no `session.conf` falso, senão abre o diálogo de escolha.)
- **lxqt-panel**: o `menu_file` do `mainmenu` precisa de caminho completo (o nome não é procurado em `~/.config/menus`).
- **lxqt-panel**: o menu do `mainmenu`/`fancymenu` herda a fonte do botão (negrito); o QSS força peso normal em `#TopLevelMainMenu` e `#TopLevelFancyMenu`.
- **lxqt-panel**: os invólucros dos plugins se chamam `#<themeId>Plugin` (ex.: `#VolumePlugin`); o plugin de discos é `LXQtMount`. Nomes de objeto confiáveis estão no código-fonte (`themeId()`, `setObjectName`); `strings` não acha os que são `QStringLiteral`.
- **lxqt-panel, Inicialização rápida**: os botões só aceitam regras pelo nome da classe (`QuickLaunchButton`), não por `#QuickLaunch QToolButton`. `min/max-width/height` medem o conteúdo: o estilo Windows soma 2 px de moldura de cada lado. O botão "Mostrar área de trabalho" é o próprio `#ShowDesktop` e usa as mesmas medidas (23x22).
- **QSS, comentários**: não escreva `/* ... */` dentro de um comentário (não há aninhamento; o primeiro `*/` fecha tudo e o resto vira regra inválida). Os marcadores da variante são comentários próprios, numa linha só.
- **QSS**: o `border-image` pinta o miolo da imagem por cima do `background`. As imagens de moldura (`frame.png`, `field.png`) têm miolo transparente por isso.
- **Botões das tarefas**: o estilo Windows pinta a sombra externa de preto (`QPalette::Shadow`, que a paleta do LXQt não define); por isso o relevo vem de `border-image` (`button*.png`, sombra `#404040`). Imagem com miolo transparente sai com as bordas misturadas (`#7F7F7F`) ao esticar: o miolo das imagens é opaco, e o xadrez da tarefa ativa usa `... 2 repeat`. A tarefa urgente tem imagem própria, porque o miolo cobre o `background`.
- **QSS**: botões do Qt somam margens internas; o botão Iniciar usa `padding` negativo para chegar aos 59 px.
- **lxqt-config-appearance** reescreve `~/.config/gtk-3.0/settings.ini`; configurações GTK do tema devem ir para os arquivos do sistema (`/etc/xdg/gtk-3.0/settings.ini`).
- **Openbox**: no LXQt atual o Openbox lê `~/.config/openbox/rc.xml` (não `lxqt-rc.xml`). Bordas são de uma cor só; o relevo 3D de 2 px só existe com o extra do picom.
- **picom**: o shader do extra reconhece a sombra dos botões pela cor `#817E7A`, gerada por `.bg.shadow: 101` no `themerc`. Não mude um sem o outro. Regras usam `_NET_FRAME_EXTENTS@` (o `@` lê a janela do aplicativo).
- **Testar o menu com `DESTDIR`**: o `AppDir`/`DirectoryDir` do `.menu` instalado aponta para `/usr/share/windows-classic` (caminho final, sem `DESTDIR`); no teste, troque no `.menu` da raiz falsa, ou o painel lê os arquivos do sistema.
- **SDDM**: com um `qmldir` na pasta do tema, só os tipos listados nele ficam visíveis; todo componente novo precisa entrar no `qmldir`. Não dê a uma função QML o nome de uma função global do JS (ex.: `escape`): o tipo deixa de carregar. Teste com `sddm-greeter-qt6 --test-mode --theme <pasta>` no Xvfb; os erros aparecem em vermelho na tela do tema padrão (use uma tela alta para ler tudo).
- **SDDM**: os bitmaps do msgina têm 413 px; o diálogo mostra só 411 (274 DLU).
- **Bitmaps extraídos com `7z`**: em muitos recursos BITMAP (msgina 101/103/107, explorer 167) o `bfOffBits` sai 2 bytes adiante, porque o recurso tem 2 bytes a mais no fim. Cada linha fica deslocada (4 px em 4 bits, 2 px em 8 bits) e a sobra aparece na borda (era a "coluna preta" da faixa do menu). Os `build.sh` corrigem com `corrige_bmp` (dados logo depois da paleta). Confira com o print do XP: a faixa do menu ficou idêntica pixel a pixel.
- **SDDM (X11)**: a tela de logon roda antes de qualquer configuração do usuário. A resolução do LXQt (`lxqt-config-monitor`) e o cursor do fundo são aplicados pelo `SDDM/windows-classic-xsetup` (`[X11] DisplayCommand`). O `xsetroot` do próprio SDDM tem limite de 1 s e falha no boot da VM. No Xvfb não dá para medir o cursor da janela raiz nem mudar a resolução com `xrandr`; o cursor sobre a janela do tema dá para medir com XFixes (`XFixesGetCursorImage`).
- **GTK 3 sem compositor**: a janela dos menus não recebe decoração CSD, então a moldura em `window decoration` não aparece. O `gtk-menu.css` desenha a moldura em `window.popup:not(.csd) > menu`.
- **GTK 3, menus**: qualquer espaço horizontal no indicador `check`/`radio` de um item de menu (padding ou margin) soma 2 px na altura do item. O espaço até o texto fica na margem do rótulo (`xp.css`). Meça alturas com `get_allocated_height()` num app Python de teste, não só pela captura.
- **GTK 3**: a classe `.default` sai do botão padrão quando outro botão tem o foco (como no Windows). Para testar a moldura, ponha o foco num campo de texto.
- **Captura no Xvfb**: o `xwd -root` mostra os menus GTK (janelas ARGB) pretos, até com o Adwaita. Para GTK, capture com `magick import -window root saida.png`.
- **GTK 4**: `button.image-button > image` tem padding de 4 px; regras para os botões da barra de título precisam de `.image-button` no seletor para vencer.
- **GTK 4 pelo `gtk.css` do usuário**: a folha do libadwaita também carrega (com `GTK_THEME` ela não carrega), e põe negrito nos botões. Teste os dois jeitos.
- **Testar GTK 4 sem instalar**: o usuário não tem `gtk4`/`libadwaita`. Baixe os pacotes (`pacman -Sp gtk4 libadwaita` + `curl`), extraia no scratchpad e use `LD_LIBRARY_PATH` e `GI_TYPELIB_PATH`.
- **Testes com Firefox no Xvfb**: nunca `pkill firefox` (mata o Firefox real do usuário); guarde o PID e use `kill $PID`.
- **Testes com composição (picom)**: no Xephyr, use `Xephyr -glamor`; sem isso o picom (`glx`) deixa a tela preta. Mesmo assim (llvmpipe) ele só faz a primeira pintura: janelas abertas ou mudadas depois ficam vazias. Para cada captura, religue o picom, capture e desligue-o. O fundo de `xsetroot` não aparece com o picom; use uma janela do tipo DESKTOP pintada de `#3A6EA5` (GTK `WindowTypeHint.DESKTOP`) para ver a sombra dos menus.
- **picom em VM**: sem aceleração 3D, o backend `glx` deixa de redesenhar janelas. No Xvfb isso também acontece (llvmpipe); lá, use os testes só para a primeira pintura.

# GitHub

Repositório: https://github.com/smileyzn/windows-classic-lxqt (branch `main`).
Cada passo concluído entra como um novo commit. Commit e push só quando o usuário pedir.
- Autor dos commits: a identidade global do git do usuário (`smileyzn`).
- O envio às vezes falha com HTTP 408 ou "remote end hung up" (oscilação do GitHub, não tamanho): tente de novo algumas vezes.
- O usuário trabalha em mais de uma máquina: antes de mexer, rode `git fetch` e confira se o `origin/main` está à frente.

# Referências
Há um tema com um resultado semelhante em:
https://github.com/pixelocdguy/windows-classic

Não devemos copiar a risca, mas usar alguns recursos do mesmo.
A intenção é criar um tema atualizado com o LXQT

# Ferramentas
Qualquer ferramenta que precisar para instalação no Arch Linux, me mostre como posso intalar.

Já usadas no projeto:

```bash
sudo pacman -S --needed cabextract 7zip icoutils imagemagick xorg-xcursorgen git github-cli \
    xorg-server-xvfb xorg-xwd xterm xdotool noto-fonts picom sddm gtk3-demos \
    xorg-xrandr xorg-xsetroot python
```
