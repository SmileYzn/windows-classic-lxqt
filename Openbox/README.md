# Openbox — Windows Classic

Tema de janelas do Openbox que reproduz o tema **Windows Clássico** do Windows XP SP3.

## De onde vem cada recurso

| Recurso | Origem no XP |
|---|---|
| Cores (título, botões, menus) | `I386/HIVEDEF.INF` → `HKCU\Control Panel\Colors` |
| Medidas (moldura de 4 px, título de 18 px) | `I386/HIVEDEF.INF` → `WindowMetrics` |
| Glifos dos botões (✕ ▁ □ ❐) e seta de submenu | Pixel art em `build.sh`, com o tamanho e a posição dos botões do Classic |
| Fonte | **Noto Sans** do sistema (no XP era Tahoma) |

Os glifos já vêm gerados em `windows-classic/openbox-3/*.xbm`. Para gerá-los de novo:

```bash
./build.sh
```

## Instalação

```bash
# 1. Fonte Noto Sans
sudo pacman -S --needed noto-fonts

# 2. Instala no sistema (/usr/share/themes)
sudo ./install.sh

# 3. Ativa no seu usuário, sem sudo (cria backup de ~/.config/openbox/rc.xml)
./install.sh --apply
```

O script só instala no sistema: uma cópia em `~/.local/share/themes` teria prioridade e esconderia as atualizações. O `--apply` não copia arquivos.

O `--apply` define no `rc.xml`:
- tema `windows-classic`;
- ordem dos botões `NLIMC` (ícone, título, minimizar, maximizar, fechar);
- fonte Noto Sans 8 nos menus, como no XP, e **Noto Sans Bold 9** no título. O título é a única exceção aos tamanhos da Tahoma do XP (8 negrito): o Openbox calcula a altura da barra e dos botões a partir da fonte, e só com a Bold 9 (e o `padding.height: 1` do `themerc`) a barra fica com 18 px e os botões com 14 px, como no XP (a 96 DPI). Com a Bold 8 os botões ficariam com 12 px.

Sem o `--apply`, também dá para escolher o tema em **Configurações do LXQt → Aparência → Tema do Gerenciador de Janelas**, ou no `obconf-qt`.

## Limitações conhecidas

- **Botões quadrados de 14x14 px** (no XP, 16x14): o Openbox não tem largura de botão separada da altura.
- O Openbox desenha bordas de **uma cor só** e relevos de 1 px. Por isso, a moldura do XP aparece como uma moldura cinza lisa de 4 px, e os botões têm relevo simples. Eles afundam ao clicar, com o glifo deslocado 1 px, como no Windows.
  → O extra opcional [`Extras/Picom`](../Extras/Picom) desenha o relevo 3D de 2 px por cima, via compositor. **O tema não depende dele.**
- Os botões são quadrados (14×14); no XP são 16×14.
- Entre o título e a janela fica uma faixa de 4 px (a largura da borda); no XP é 1 px.
