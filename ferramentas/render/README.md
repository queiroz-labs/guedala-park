# Render realista (vídeo do apartamento)

Objetivo: vídeo fotorrealista do projeto R55, sem custo de ferramentas. Estado: **teste da sala feito em 04/12/2026** (três imagens 1080p), aguardando a opinião de Elias sobre o visual antes de câmeras em movimento.

| O quê | Vigente |
|---|---|
| Motor | Blender 5.2.5 LTS portátil, Cycles + OptiX (RTX 4070), denoise; fora do repositório em `../ferramentas_locais/blender_dl/` |
| Texturas | Poly Haven CC0: `laminate_floor_02` (vinílico), céu `kloofendal_48d_partly_cloudy_puresky`; em `../ferramentas_locais/texturas/` |
| Geometria | GLB exportado do CAD vigente por [exportar_glb.FCMacro](exportar_glb.FCMacro), somente leitura; SHA do `.FCStd` igual antes/depois (04/12: `4a9026…216c`) |
| Cena | [cena_sala.py](cena_sala.py): materiais, luz, teto e três câmeras da sala |
| Tempo | ~30 s por quadro 1080p/512 amostras; prévia 960×540/64 amostras ~3 s |

## Como rodar

```powershell
& "$env:LOCALAPPDATA/Programs/FreeCAD-1.1.4/bin/freecad.exe" ferramentas/render/exportar_glb.FCMacro
& "..\ferramentas_locais\blender_dl\blender-5.2.5-windows-x64\blender.exe" -b -P ferramentas/render/cena_sala.py -- "$env:TEMP\guedala_render\R55.glb" "..\ferramentas_locais\texturas" "$env:TEMP\guedala_render\sala" final
```

Saídas (`.glb`, `.blend`, PNG, vídeo) ficam fora do git. Só imagem ou vídeo aprovado por Elias entra no projeto (em `06_Entregas/` se for enviado).

## O que a cena faz

- Mantém as cores do CAD/site e troca só o sombreamento: MDF fosco com aresta suavizada, tecido nos estofados, granito com pontilhado, metal, vidro e espelho.
- Piso: textura de madeira no sólido `Vinilico_continuo…`; paredes em off-white quente (tom aproximado de Algodão Egípcio, amostra pendente); teto plano a 2,55 m, só para fechar a luz (laje não modelada).
- Remove do vídeo marcadores (Minifix, travas), gabaritos e reservas transparentes; remove cópias idênticas exportadas em dobro.
- Luz: sol de fim de tarde de dezembro (azimute 250°, 14° de altura), **ilustrativo**. Eixos do modelo: −Y ≈ 243° (janela da sala), +X ≈ 153° (banheiro). Céu HDRI genérico; fita 3000 K sob a prateleira alta da TV.
- O vidro deixa passar a sombra do sol (vidro fino); sem isso o Cycles bloqueia a luz direta.

## Limites

Imagem ilustrativa do projeto nominal R55: não confirma medidas, produtos, tons por amostra nem a vista real do 8º andar. Pela janela da sala aparece a fachada da ala do escritório (geometria do corte). Sofá, mesa e equipamentos são os volumes simplificados do CAD; a decoração ainda não foi incluída.

## Próximos passos

1. Elias avalia o visual das três imagens.
2. Decoração ilustrativa (almofadas, manta, plantas, livros, louça), marcada como não projeto.
3. Câmeras em movimento (6–8 tomadas de 5–8 s) para os demais ambientes; prévia em EEVEE, final em Cycles; montagem no DaVinci Resolve.
