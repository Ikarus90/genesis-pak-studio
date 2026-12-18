# Áudio

O menu toca **VGM/VGZ** (YM2612 + SN76489). Você pode usar os sons prontos do projeto, os seus próprios arquivos
(na interface, ou `--music`, `--sfx-move`, `--sfx-confirm` no CLI) ou nenhum som.

## Sons prontos (originais, licença MIT)
Composições feitas para este projeto, inspiradas no estilo de menu do 6-Pak (nada copiado da Sega). Ficam em
`app/genesispak/data/sounds/` e são geradas por `app/tools/makesound.py`.

| Tipo | Opções |
|---|---|
| Música do menu (loop ~24–37 s) | **Pista Neon** (animada), **Fliperama** (rápida, tom menor), **Praia 16 bits** (calma), **Chefão** (tensa); *metalizadas:* **Aço Forjado** (riff pesado), **Engrenagens** (industrial), **Cromo** (metal rápido) |
| Som de mover | **Blip duplo**, **Tique agudo**, **Deslize**; *metalizados:* **Clang metálico**, **Tilintar de aço**, **Laser metálico** |
| Som de confirmar | **Arpejo de início**, **Moeda**, **Power-up**; *metalizados:* **Forja** (martelada), **Lâmina** (shing), **Trovão metálico** |

A sonoridade "metalizada" vem de FM com feedback máximo e razões inarmônicas entre operadores (mul 3, 5, 7), que geram harmônicos duros e de timbre metálico; as músicas metal ainda usam o PSG para dobrar a quinta do acorde, como uma guitarra de power chord.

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
