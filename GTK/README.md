# GTK: Windows Classic

Tema GTK que reproduz o **Clássico do Windows XP** nos aplicativos GTK, com as mesmas cores do estilo Qt "Windows" e da paleta `windows-classic` do LXQt. Assim, apps GTK (Firefox, GIMP, Thunar, Mousepad...) e apps Qt ficam iguais na mesma sessão.

| GTK 3 | GTK 4 / libadwaita |
|---|---|
| ![Widgets GTK 3](preview.png) | ![App libadwaita](preview-gtk4.png) |

| Versão | Pasta | Situação |
|---|---|---|
| GTK 3 | `windows-classic/gtk-3.0` (+ links `gtk-3.22` e `gtk-3.24`) | ✅ |
| GTK 4 e libadwaita | `windows-classic/gtk-4.0` | ✅ |

Não há tema GTK 2: o `gtk2` saiu dos repositórios oficiais do Arch, e nenhum app instalado pelos repositórios usa mais essa versão.

O tema é instalado na mesma pasta do tema do Openbox (`themes/windows-classic`): um só nome de tema para as janelas e para os widgets.

## Origem

A base do GTK 3 e do GTK 4 é o tema GTK do **windows-classic-xfce** ([smileyzn/windows-classic-xfce](https://github.com/smileyzn/windows-classic-xfce)), o tema do XP Clássico para o XFCE. Ele vem do **Win2k** ([smileyzn/win2k](https://github.com/smileyzn/win2k)), que é baseado no [Chicago95](https://github.com/grassmunk/Chicago95). Os dois temas foram juntos numa mesclagem de 3 vias, com o Win2k como ancestral comum: vale o tema do XFCE, mais os ajustes que só existiam aqui.

Do tema do XFCE:

| O quê | Como fica | Onde |
|---|---|---|
| Medidas do XP | barra de menus de 19 px (`SM_CYMENU`), itens de menu de 18 px, separador de 9 px com linha 3D, item aberto da barra de menus rebaixado e com texto preto | `gtk-3.0/xp.css` (importado por último), `gtk-4.0/gtk-menus.css` |
| Áreas brancas (Window) | `#FFFFFF` (o Win2k usava `#FCFCFC`) | `xp.css`, `gtk-4.0/gtk.css` |
| Polegar da barra de rolagem | relevo exato no pixel, 16 px, na ordem do `DrawEdge` | `xp.css` |
| Caixinhas +/− das árvores | as do Explorer do XP (9x9, borda `#808080`), nítidas: vão no `gtk-3.0/gtk.gresource`, que o GTK 3 lê como ícones (uma imagem `url()` sairia esticada e borrada) | `tools/adaptar-gtk3-xp.py` |
| Botões da barra de título CSD (GTK 3) | o glifo vem desenhado no fundo do botão, independente do tema de ícones | `gtk-3.0/buttons/window_button_*.png`, `tools/gerar-glifos-janela.py` |
| Marca do Explorer no Thunar | bandeira do XP em fundo branco, numa caixa de 39x22 px, tremulando enquanto a pasta carrega (50 quadros) | `I386/SHELL32.DL_`, bitmap 240 |
| Seleção na visão de ícones do Thunar | como no Explorer: fundo azul só atrás do nome, ícone tingido de azul; cinza com a janela inativa | `apps/thunar.css` |
| Barras de ferramentas | botões planos, que só ganham relevo com o mouse em cima, como no Explorer | `gtk-buttons.css` |

Só deste projeto, mantidos por cima:

| O quê | Como fica | Origem |
|---|---|---|
| Moldura do botão padrão, retângulo de foco (WindowFrame) | `#000000` (cor `@window_frame`) | `I386/HIVEDEF.INF` (0 0 0) |
| Botão padrão / pressionado | moldura preta / preta + cinza, texto 1 px abaixo | `DrawFrameControl` do Windows |
| Calha da barra de rolagem | xadrez de `#FFFFFF` e `#D4D0C8`, como no XP e no estilo Qt "Windows" | `HIVEDEF.INF` (Scrollbar 212 208 200) |
| Links | `#0000FF`, visitados `#800080`, sublinhados | paleta Qt do projeto |
| Itens de menu marcados | só o glifo ✓ ou •, sem caixa (GTK 3 e GTK 4) | `DFCS_MENUCHECK` / `DFCS_MENUBULLET` |
| Barra de título CSD (GTK 4) | 18 px, botões 16x14 com os glifos em pixel art do tema do Openbox, degradê também no libadwaita (o tema do XFCE usa 22 px e botões 18x18) | `HIVEDEF.INF` (CaptionHeight) |
| Moldura da janela CSD sem compositor (GTK 4) | `EDGE_RAISED` de janela, 4 px (`#D4D0C8`/`#FFFFFF` por fora, `#808080`/`#404040` por dentro) | `DrawEdge` do Windows |

Ficaram de fora as partes que só servem no XFCE: Whisker Menu, ajustes do painel do XFCE, tela de login do LightDM, notificações do xfce4-notifyd e o xfwm4.

As cores do esquema Clássico são as mesmas da paleta Qt do projeto: face `#D4D0C8`, sombra escura (ButtonDkShadow) `#404040`, seleção `#0A246A`, títulos `#0A246A → #A6CAF0` e `#808080 → #C0C0C0`, dicas `#FFFFE1`.

### Imagens

- `build.sh` gera o que vem da mídia do XP (a marca do Explorer, da `SHELL32.DL_`) e o que é desenhado em pixel art (calha da barra de rolagem e glifos do menu, copiados também para o `gtk-4.0`):

```bash
./build.sh /caminho/para/I386
```

- `tools/adaptar-gtk3-xp.py` desenha as caixinhas +/− das árvores, gera o `gtk-3.0/gtk.gresource` e garante a sombra `#404040` nas imagens do `gtk-3.0`. Rode de novo depois de mudar imagens; é idempotente. Requer `imagemagick` e `glib2`.
- `tools/gerar-glifos-janela.py` desenha os glifos nos botões da barra de título do GTK 3 (`window_button_*.png`). Requer `python-pillow`.
- `tools/xp-dkshadow.py` faz a mesma conversão da sombra (preto vizinho de `#808080` vira `#404040`) em qualquer imagem, por exemplo nas do `gtk-4.0/assets`. Também é idempotente.
- Os glifos dos botões da barra de título do GTK 4 (`gtk-4.0/assets/titlebutton-*.png`) são os `.xbm` do tema do Openbox (`../Openbox/build.sh`) convertidos para PNG.

## Fontes

Os tamanhos são os da Tahoma no XP, com a **Noto Sans** no lugar dela:

| Onde | XP | Aqui |
|---|---|---|
| Menus, caixas de diálogo, dicas, texto de janela | Tahoma 8 | Noto Sans 8 (`gtk-font-name`) |
| Barra de título ativa e inativa (CSD) | Tahoma 8 negrito | Noto Sans 8 negrito (fixo no CSS) |

O `gtk-font-name = Noto Sans 8` está no `settings.ini` do tema e é gravado também pelo `install.sh --apply` e `--default`. O LXQt grava a fonte dele no `~/.config/gtk-3.0/settings.ini`; o `LXQT/apply.sh` a deixa em Noto Sans 8. Com essa fonte, a 96 DPI, a barra de menus tem 19 px e os itens de menu 18 px, como no XP.

## Instalação

```bash
sudo ./install.sh              # instala em /usr/share/themes/windows-classic
```

Depois, ative no seu usuário:

```bash
./install.sh --apply
```

- **GTK 3 e GTK 4:** grava `gtk-theme-name=windows-classic` em `~/.config/gtk-3.0/settings.ini` e em `~/.config/gtk-4.0/settings.ini`.
- **libadwaita:** os apps libadwaita ignoram o `gtk-theme-name` e só leem `~/.config/gtk-4.0/gtk.css`. Por isso o script põe nesse arquivo uma linha marcada (`/* windows-classic-lxqt: tema GTK 4 */`) com um `@import` do `gtk.css` do tema. O resto do arquivo fica como está.
- **Backup:** tudo é feito com backup (`*.bak.AAAAMMDDhhmmss`). Para desfazer no libadwaita, apague essa linha.

O GTK 3 também pode ser ativado em **Configurações do LXQt → Aparência → Estilo GTK**. O LXQt grava a escolha em `~/.config/gtk-3.0/settings.ini` junto com a fonte dele (Noto Sans 8 com o `LXQT/apply.sh`).

Padrão do sistema, para quem não escolheu outro tema (não alcança os apps libadwaita):

```bash
sudo ./install.sh --default    # /etc/xdg/gtk-3.0/settings.ini e /etc/xdg/gtk-4.0/settings.ini
```

Apps já abertos continuam com o tema antigo até serem reabertos (ou até o `xsettingsd` avisar, se estiver instalado).

O `install.sh` só instala no sistema: uma cópia em `~/.local/share/themes` teria prioridade e esconderia as atualizações. O `--apply` só ativa, sem copiar arquivos. Para testar um tema já instalado, abra um app forçando o tema:

```bash
GTK_THEME=windows-classic gtk3-widget-factory   # pacote gtk3-demos
GTK_THEME=windows-classic gtk4-widget-factory   # pacote gtk4-demos
```

## Limitações conhecidas

- **Menus sem compositor**: sem o picom, o GTK 3 não dá decoração CSD à janela dos menus. O tema herdado desenhava a moldura só na decoração, e os menus apareciam sem borda. Aqui o próprio menu desenha a moldura nesse caso (`window.popup:not(.csd) > menu`). Com o picom, a decoração CSD é usada.
- **libadwaita**: o título fica centralizado na barra (no XP ele fica à esquerda). A posição é decidida pelo app, não pelo CSS.
- **GTK 4.24**: o `GtkSpinner` aparece como um círculo girando. A ampulheta do Win2k foi feita para o GTK 4.22 e, no teste com o 4.24, não aparece.
- O **botão padrão** só tem a moldura preta quando nenhum outro botão está com o foco. O GTK 3 faz como o Windows e passa o "padrão" para o botão focado.
- O `MessageDialog` do GTK 3.24 não mostra ícone, e os botões ocupam a largura toda. No XP, os botões têm 75x23 px e ficam centralizados.
- Os comentários do CSS herdado ainda citam o Windows 2000 e o Windows 95 em vários lugares, e os do GTK 4 estão em inglês, como no Win2k. As medidas são as mesmas no XP Clássico.
- **Seleção no Thunar**: o visual do Explorer (fundo azul só atrás do nome) exige o "Realce de arquivos" do Thunar desligado (**Ver → Mostrar realce de arquivo**). Com ele ligado, o Thunar desenha no próprio código um retângulo arredondado sobre o ícone e o nome.
- **Barras de rolagem**: o GTK 3 as esconde (modo "overlay"), e o tema não consegue mudar isso. Só a variável de ambiente `GTK_OVERLAY_SCROLLING=0` mostra as barras sempre, por exemplo com `echo 'export GTK_OVERLAY_SCROLLING=0' >> ~/.xprofile`.
