# Changelog

## 6.12 (tema de Natal)
* Visual natalino: cores vermelho/verde/dourado, pisca-pisca no topo, gorro de Papai Noel no logo e neve caindo. O fundo da cidade continua o mesmo.
* Botão "Efeitos" (canto inferior) liga/desliga neve e luzes, e lembra a escolha. Respeita "reduzir movimento" do sistema.

## 6.11 (correção da rolagem do fundo)
* **ROM:** a rolagem vertical (e portanto as diagonais) não funcionava no cartucho. O compilador (LLVM m68k) salvava uma variável de 16 bits com um `movem.l` de 4 bytes e sobrescrevia o ponteiro de `scroll_y` no laço do menu. A rolagem e o pulso de cor agora ficam em funções próprias, e o `menu/build.sh` falha se esse padrão de spill reaparecer.
* **Interface/prévia:** as direções horizontais estavam invertidas (esquerda ia para a direita, e as diagonais saíam trocadas). Agora ← → ↖ ↗ ↙ ↘ ↑ ↓ correspondem ao movimento real, na prévia e na ROM.

## 6 (web + abas)
* Interface em **abas** (Jogos, Fundo, Textos e cores, Música e sons, Conversor, Cartucho e gerar).
* Prévia **animada**: fundo rolando e cascata de capas, igual ao menu da ROM (camadas servidas pelo backend, composição em canvas).
* **Seletor de tamanho do cartucho** (1/2/4/7/15/32 MB ou automático) com verificação do que cabe, preenchimento 0xFF e avisos.
* Versão **web** (Pyodide + GitHub Pages) e roteador independente do HTTP (`server.Router`, `genesispak.webapi`).


## 5
* Neutraliza escritas em `$A130F1` dos jogos (S&K/Sonic 3), que remapeavam o menu no mapper SSF.
* Conversor: salvar PNG em pasta e aplicar a imagem convertida em um jogo ou no fundo, sem salvar no PC.
* Empacotamento corrigido (a interface do v4 estava desatualizada).
## 4
* Animação em cascata das capas, modelada no 6-Pak (baseada no tempo do VBlank).
## 3
* Rolagem de fundo corrigida (hscroll por célula tem passo de 32 bytes).
## 1–2
* Primeira versão: GUI AppImage, menu em C, capas 80×80, fundo, música VGM, sons, conversor.

## 6.1 (web: tela de carregamento)
- Versão web: tela de carregamento bloqueante; o programa só abre depois de baixar o motor, carregar o código e passar num autoteste (imagens, ROM e prévia).
- Corrigido: a interceptação de `fetch` quebrava os downloads do próprio Pyodide (chamados com objeto URL), travando em "Carregando motor Python".
- Mensagem de erro com a etapa que falhou e botão "Tentar de novo"; cache-busting de `web.js` e `genesispak.zip`.

## 6.2 (aba Fundo)
- 16 padrões prontos (losangos, xadrez, listras, bolinhas, grade, tijolos, ondas, zigue-zague, anéis, estrelas, degradês, esferas) com 2 cores editáveis.
- Rolagem por direção (parado, lateral, subindo, descendo, diagonais) + velocidade, no lugar dos números X/Y.
- Corrigido: tamanho, escurecer, dither e rolagem não afetavam o padrão padrão nem a prévia; agora prévia e ROM usam a mesma fonte (`Project.bg_source`).
- Explicação do dither na interface.

## 6.3
- Dither de verdade: não reduz mais à paleta de 9 bits antes de pontilhar (fundo, conversor e capas).
- README principal só com a versão online. Notas completas em `releases/README.md`.

## 6.4
- Renomeado para **Genesis Pak Studio** (interface, textos, documentação, links do repositório). Pacote Python interno renomeado de `mdms` para `genesispak` (comando: `python -m genesispak`).

## 6.5
- Novo visual: cabeçalho com resumo, abas com ícones e passo a passo (voltar/próximo), cartões de jogo com número, moldura de TV na prévia, grade de padrões, campos de texto organizados, layout responsivo (prévia no topo no celular) e rodapé.

## 6.6
- Sons prontos originais: 4 músicas de fundo (Pista Neon, Fliperama, Praia 16 bits, Chefão), 3 sons de mover e 3 de confirmar, gerados por `app/tools/makesound.py`. Seleção na aba Música e sons e na CLI.

## 6.7
- Mini player na aba Música e sons (emulador YM2612/PSG em JavaScript): ouvir música e efeitos, progresso, volume, repetição; sons opcionais na prévia ao navegar.

## 6.8
- Sons "metalizados": 3 músicas (Aço Forjado, Engrenagens, Cromo) e 6 efeitos (Clang, Tilintar de aço, Laser, Forja, Lâmina, Trovão).

## 6.9
- Fundo do site: cidade noturna em pixel art 16 bits (original, gerada por `app/tools/makecity.py`), fixa atrás da página.

## 6.10
- SEO: texto "O que é" e perguntas frequentes visíveis, dados estruturados (JSON-LD), og:image 1200x630, sitemap com data, link para o perfil.
