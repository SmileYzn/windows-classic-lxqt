# LXQT — Windows Classic

Tema do LXQt (painel, menu Iniciar, Executar e notificações) e paleta de cores no padrão **Clássico do Windows XP**. Foi feito para o estilo Qt **Windows**, que já vem no LXQt e desenha botões, menus e os botões das tarefas no padrão Clássico.

![Barra de tarefas](windows-classic/preview.png)

## Conteúdo

| Arquivo | O que faz |
|---|---|
| `windows-classic/lxqt-panel.qss` | Barra de tarefas com relevo, botão **Iniciar**, menu Iniciar com a faixa lateral, bandeja afundada com o relógio e dicas amarelas |
| `windows-classic/lxqt-runner.qss` | Executar (Alt+F2) com moldura e botão de fechar do Classic |
| `windows-classic/lxqt-notificationd.qss` | Notificações no estilo do balão do XP |
| `windows-classic/images/` | Imagens geradas por `build.sh` |
| `variants/small-icons.qss` | Trechos do menu Iniciar da variante **windows-classic-small-icons** (ícones pequenos); o `install.sh` gera a variante com `variants/apply-variant.awk` |
| `palettes/windows-classic` | Paleta de cores do esquema Clássico |
| `menu/` | Menu Iniciar no formato do XP (arquivo `.menu`, entradas e pastas) |

## De onde vem cada recurso

| Recurso | Origem |
|---|---|
| Bandeira do botão Iniciar (16×16) | `I386/EXPLORER.EX_`, bitmap 176 |
| Faixa "Windows XP Professional" do menu Iniciar | `I386/EXPLORER.EX_`, bitmap 167 (idêntica pixel a pixel a um print do XP) |
| Cores (face `#D4D0C8`, destaque `#0A246A`, dicas `#FFFFE1`…) | `I386/HIVEDEF.INF` → `Control Panel\Colors` |
| Relevos 3D, setas e botão de fechar | Desenhados em `build.sh`, com as cores acima. Os botões das tarefas usam essas imagens (`button.png`, `button-checked.png` com o xadrez da tarefa ativa, `button-urgent.png`), porque o estilo Windows pinta a sombra externa de preto, e no XP ela é `#404040`; conferidos pixel a pixel com um print do XP |

Para gerar as imagens de novo: `./build.sh /caminho/para/I386`.

## Menu Iniciar do XP

`menu/windows-classic-applications.menu` organiza o `mainmenu` como o menu Iniciar clássico do XP:

```
Favoritos          (favoritos do LXQt ou atalhos da Inicialização rápida)
───────────────
Programas ▸        (Acessórios ▸ [Acessibilidade ▸, Ferramentas do sistema ▸], Gráficos ▸, Internet ▸, Jogos ▸...)
Documentos ▸       (Meus documentos = pasta pessoal, ─────, pastas XDG do usuário)
Configurações ▸    (Painel de controle + configurações do sistema)
Pesquisar ▸        (Arquivos ou pastas...)
Ajuda e suporte
Executar...
───────────────
Fazer logoff...
Desligar o computador...
```

Em **Documentos**, "Meus documentos" abre a pasta pessoal (no XP, "Meus documentos" era a pasta que guardava as outras). Depois do separador vêm as pastas XDG do usuário, com o nome real de cada uma: Área de trabalho, Downloads, Imagens, Músicas e também as que ele acrescentou no `~/.config/user-dirs.dirs`. Elas são criadas pelo `windows-classic-user-dirs` em `~/.local/share/applications/windows-classic-xdg-*.desktop`, a cada login (autostart do LXQt) e no `apply.sh`. Pasta que deixou de existir some do menu (`NoDisplay=true`).

No topo, no lugar dos atalhos fixados do XP (Catálogo do Windows, Windows Update), ficam os **favoritos do LXQt**: a lista do "Adicionar aos favoritos" do menu fancymenu, guardada no `panel.conf` (`favorites\N\desktopFile`). Se ela estiver vazia, entram os atalhos da Inicialização rápida, na mesma ordem. O `windows-classic-favorites` copia cada um para `~/.local/share/applications/windows-classic-fav-NN.desktop` (até 20), a cada login e no `apply.sh`; para atualizar na hora, rode `/usr/share/windows-classic/windows-classic-favorites`. Sem favoritos, o menu começa em Programas, sem separador. Os favoritos aparecem com o nome genérico (`GenericName`: "Gerenciador de arquivos", "Editor de texto"), como no XP ("Internet", "E-mail"), o que também deixa o menu mais estreito; se o nome genérico não tiver tradução para o idioma do usuário, fica o nome do aplicativo.

No primeiro nível, os ícones têm 32 px e os itens 48 px, como no XP (medido num print: faixa a 3 px da borda, ícone a 34 px e texto a 82 px da borda esquerda do menu). No XP, os atalhos fixados usam ícones de 48 px; o `QMenu` tem um tamanho de ícone só, então os favoritos ficam com 32 px. "Documentos" usa o ícone `document-open-recent` (documentos recentes, como no XP). Nos submenus, os ícones têm 16 px. Os nomes têm tradução para pt_BR, e os ícones usam nomes freedesktop (`folder-documents`, `system-run`, `system-shutdown`…), que o tema de ícones deve fornecer.

### Duas opções: ícones grandes ou pequenos

Como em "Personalizar o menu Iniciar clássico" do XP, o menu tem duas aparências, cada uma num tema do LXQt:

| Tema do LXQt | Menu Iniciar |
|---|---|
| `windows-classic` | Ícones grandes (32 px), itens de 48 px e a faixa "Windows XP Professional" (padrão) |
| `windows-classic-small-icons` | "Mostrar ícones pequenos no menu Iniciar": sem a faixa, ícones de 16 px e itens de 20 px, iguais aos dos submenus; o menu fica mais baixo e mais estreito |

O resto (painel, Executar, notificações) é igual nos dois. A variante não fica no repositório como uma cópia: o `install.sh` copia o `windows-classic` e troca, no `lxqt-panel.qss`, os trechos marcados com `/* [nome] */` … `/* [/nome] */` pelos de mesmo nome em `variants/small-icons.qss`. Ao mexer no menu do tema principal, confira se os trechos marcados ainda servem para a variante (o `awk` falha se um trecho sumir de um dos lados). Para trocar: `./apply.sh --small-icons` ou **Configurações do LXQt → Aparência → Tema do LXQt**.

## Instalação

```bash
sudo ./install.sh        # /usr/share/lxqt/themes (os dois temas) e /usr/share/lxqt/palettes
./apply.sh               # no seu usuário: tema, paleta, estilo Windows e Noto Sans 8
./apply.sh --panel       # idem, e o painel no layout do XP
./apply.sh --small-icons # menu Iniciar com ícones pequenos (combina com --panel)
```

O `install.sh` só instala no sistema: uma cópia em `~/.local/share/lxqt` teria prioridade e esconderia as atualizações. Se você instalou uma versão antiga sem `sudo`, mova para fora `~/.local/share/lxqt/themes/windows-classic`, `~/.local/share/lxqt/palettes/windows-classic`, `~/.config/menus/windows-classic-applications.menu` e `~/.local/share/windows-classic`.

O `apply.sh` faz backup de `~/.config/lxqt/lxqt.conf` e `panel.conf`. Com `--panel`, o painel fica assim: **Iniciar** (menu clássico `mainmenu`, com o menu do XP e sem o campo de busca), Inicialização rápida (mantém os seus atalhos), "Mostrar área de trabalho" no começo da Inicialização rápida, tarefas com até 160 px e bandeja (ícones, volume e relógio), com 30 px de altura. As medidas (barra de 30 px, botões de 22 px de altura, Inicialização rápida em botões de 23x22, 3 px entre tarefas, caixa da bandeja de 24 px) foram tiradas pixel a pixel de um print do XP a 1024x768. O texto do botão segue o idioma ("Iniciar" em português).

Também dá para fazer tudo à mão em **Configurações do LXQt → Aparência**: tema do LXQt "windows-classic" (ou "windows-classic-small-icons"), estilo dos widgets "Windows" e paleta "windows-classic".

## Observações

- O menu do XP é o **`mainmenu`** (menu em cascata). O `fancymenu` (duas colunas) tem o mesmo botão Iniciar, mas não usa arquivos `.menu`, então não recebe a estrutura do XP.
- O `menu_file` precisa do caminho completo: o painel não procura o nome em `~/.config/menus`.
- No `lxqt-panel` 2.x, toda seção de plugin no `panel.conf` precisa de `type=` (por exemplo, `type=mainmenu`). Sem isso o plugin não é carregado, e nenhum erro aparece.
- O botão Iniciar não fica "afundado" enquanto o menu está aberto: o painel não informa esse estado ao tema.
- A bandeja vira uma caixa só, do primeiro ícone até o relógio, quando os plugins estão na ordem `statusnotifier, tray, volume, worldclock`.
