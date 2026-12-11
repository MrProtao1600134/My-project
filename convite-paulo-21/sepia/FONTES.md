# Fontes do vídeo-convite sépia N°21

Filmes americanos de 1927–1928: são de domínio público (obras publicadas nos EUA antes de 1931). Todos foram obtidos no Internet Archive.

- *Lights of New York* (Warner Bros., 1928). Daqui vêm a porta do clube "Night Hawk", os porteiros de smoking, a pista de dança, a mesa com cocktails e o "padrinho" a fumar charuto. ID: `lights-of-new-york_1928`.
- *Our Dancing Daughters* (MGM, 1928). Daqui vêm a festa dos balões e os casais a dançar. ID: `our-dancing-daughters_1928`.
- *It* (Paramount, 1927). Daqui vêm o exterior do Ritz à noite e o cavalheiro de laço. ID: `it-comedy-1927`.

Música: "Charleston (Fox Trot)", Golden Gate Orchestra, 1925 (Internet Archive `charleston1925`, marcado como domínio público).

Para montar o vídeo: `python3 tools/sepia_build.py <pasta-excertos> <musica.flac> convite-N21-sepia.mp4`. Os letreiros saem de `sepia/letreiros.html`, renderizados com `tools/letreiros.js`, e as legendas saem de `sepia/legendas.html`, renderizadas com `tools/legendas.js`.

## Final

O senhor de costas à janela é um plano verdadeiro de *Our Dancing Daughters* (1928). O fumo do charuto foi acrescentado depois, gerado com `tools/fumo.py` (um sistema de partículas). Nenhum dos três filmes tem um plano de um senhor de costas a fumar.
