# Vídeo — walkthrough R55 v2 (nicho da pia)

| Arquivo | O que é |
|---|---|
| [Walkthrough_R55_v2.mp4](https://github.com/queiroz-labs/guedala-park/releases/download/walkthrough-r55-v2/Walkthrough_R55_v2.mp4) | Parte 1, 84,7 s, 1080p, 24 fps: abre no thumbnail (1 s, dissolve na entrada) e segue o plano-sequência da entrada ao dormitório, com trilha sincronizada às viradas de cômodo. SHA256 `6d01453067a7…` |
| [Walkthrough_R55_parte2_v2.mp4](https://github.com/queiroz-labs/guedala-park/releases/download/walkthrough-r55-v2/Walkthrough_R55_parte2_v2.mp4) | Parte 2, 205 s: mesmo trajeto com portas e gavetas abrindo. SHA256 `f2706f3008d1…` |
| [Thumbnail_R55.jpg](https://github.com/queiroz-labs/guedala-park/releases/download/walkthrough-r55-v2/Thumbnail_R55.jpg) | 1280×720, planta vista de cima sobre o Azul Petróleo; pôster do vídeo no site e capa embutida no MP4 |

Publicado na Release `walkthrough-r55-v2` (o `.gitignore` deixa `*.mp4` fora do git); a parte 1 está na página inicial do site. A v2 mostra o nicho aberto de 28 cm do aéreo C (P10): só os quadros em que esse armário aparece foram refeitos na cena nova (parte 1: 252 de 2009; parte 2: 933 de 4896), com as mesmas câmeras, amostras, trilha e capa; as emendas foram conferidas quadro a quadro. Elias, 08/12/2026: "Aprovo, publique". A versão sem o nicho continua na Release `walkthrough-r55` (Elias, 06/12/2026: "video perfeito, pode publicar assim [...] ta aprovado"), para o caso de voltar à tag `r55-antes-nicho-pia`.

Música: Tycho, "Awake" (faixa comercial escolhida por Elias; o MP3 não fica no repositório). Imagem ilustrativa: acabamentos, decoração e paisagem da janela são nominais; não é prancha nem medida de fabricação.

Refazer: render em [ferramentas/render](../../ferramentas/render/README.md) (`walkthrough.py`), depois `montar_video.py` (thumbnail, sincronia e capa). Para refazer só um trecho: `WALK_QUADROS` com as faixas de quadros, e os PNG novos sobrepostos à sequência original.
