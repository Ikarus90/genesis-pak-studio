# Áudio

O menu toca **VGM/VGZ** (YM2612 + SN76489). Você pode usar os sons prontos do projeto, os seus próprios arquivos
(na interface, ou `--music`, `--sfx-move`, `--sfx-confirm` no CLI) ou nenhum som.

## Sons prontos (originais, licença MIT)
Composições feitas para este projeto, inspiradas no estilo de menu do 6-Pak (nada copiado da Sega). Ficam em
`app/genesispak/data/sounds/` e são geradas por `app/tools/makesound.py`.

| Tipo | Opções |
|---|---|
| Música do menu (loop ~26–37 s) | **Pista Neon** (animada), **Fliperama** (rápida, tom menor), **Praia 16 bits** (calma), **Chefão** (tensa) |
| Som de mover | **Blip duplo**, **Tique agudo**, **Deslize** |
| Som de confirmar | **Arpejo de início**, **Moeda**, **Power-up** |

CLI: `--music chefao`, `--sfx-move swoosh`, `--sfx-confirm power` (ou um caminho .vgm, ou `none`).
As músicas usam FM1–FM4 + PSG (com bateria no canal de ruído); os efeitos usam só FM5/FM6, que o player reserva para eles,
então nunca cortam a música.

## Criar os seus
Edite as melodias/acordes em `app/tools/makesound.py` e rode `python3 app/tools/makesound.py`, ou use qualquer VGM do Mega Drive.

Limites: PCM/DAC é ignorado; música até ~64 KB testada; o loop é do início (ou do ponto de loop do VGM).

## Mini player (pré-escuta)
Na aba **Música e sons** há um player que toca a música e os efeitos escolhidos, com barra de progresso, volume e repetição.
Ele usa um emulador simplificado de YM2612 + SN76489 escrito em JavaScript (renderiza o VGM em um buffer de áudio no navegador), então
funciona no site e no programa local, sem enviar nada para servidor. É uma aproximação: o timbre no Mega Drive real pode diferir um pouco.
Na prévia, marque "tocar os sons ao navegar" para ouvir o som de mover ao trocar de jogo e o de confirmar com Enter.
