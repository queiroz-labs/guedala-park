# Render realista (vídeo do apartamento)

Objetivo: vídeo fotorrealista do projeto R55, sem custo de ferramentas. Estado em 05/12/2026: **sala com estofados arredondados, decoração, janela, cortina e tapete** (quatro imagens 1080p), **seis tomadas em movimento** (T01–T06, 6 s cada, uma por cômodo, câmera nivelada), **cozinha** sem o escorredor sobre a bancada (três imagens), **quarto**, **escritório**, **banheiro** e **lavanderia** (três imagens cada). Elias aprovou o rumo em 04/12/2026: “gostei, mas espero que os limites do teste no projeto final nao existam”.

| O quê | Vigente |
|---|---|
| Motor | Blender 5.2.5 LTS portátil, Cycles + OptiX (RTX 4070), denoise; fora do repositório em `../ferramentas_locais/blender_dl/` |
| Recursos grátis (CC0) | Poly Haven, em `../ferramentas_locais/texturas` e `modelos`: piso `laminate_floor_02`, linho `rough_linen`, tapete `polar_fleece`, manta `knitted_fleece`, vista `homecoming_center_rooftop`; modelos de suculenta pequena (`potted_plant_04`), almofadas, livros, vasos, porta-retrato, bowl, maçãs, panela esmaltada e limões |
| Geometria | GLB do CAD vigente por [exportar_glb.FCMacro](exportar_glb.FCMacro), somente leitura, malha fina (desvio 0,05 %, 10°); no Blender as peças curvas são soldadas e sombreadas lisas até 35°, e cadeira do escritório, sofá-cama, lixeiras, torneiras e mangueiras (caixas no CAD) ganham forma arredondada só no vídeo; SHA do `.FCStd` igual antes/depois (04/12: `4a9026…216c`) |
| Cena | [cena_apartamento.py](cena_apartamento.py): materiais, estofados, decoração, luz; câmeras 01–04 da sala, 11–13 da cozinha, 21–23 do quarto, 31–33 do escritório, 41–43 do banheiro e 51–53 da lavanderia |
| Movimento | [animar_tomadas.py](animar_tomadas.py): tomadas T01–T06 (sala, cozinha, quarto, escritório, banheiro, lavanderia), quadros PNG retomáveis + MP4 H.264 montado no próprio Blender; câmera nivelada com deslocamento de lente (verticais retas); modo `teste` renderiza só o 1º e o último quadro |
| Walkthrough | [walkthrough.py](walkthrough.py): plano-sequência de 83,7 s, da entrada ao dormitório no roteiro de Elias (06/12/2026: entrada → mesa e sala → cozinha e lavanderia → lavanderia → mesa em detalhe → sala → painel da TV → corredor → banheiro → escritório → parede do sofá-cama → dormitório); modos `folga` (distância da câmera ao CAD), `teste` e `final` (1080p, 24 fps, 44 amostras com redução de ruído, desfoque de movimento de 90° (Elias, 06/12/2026), encurtado nos giros rápidos, e profundidade de campo f/6.3); viradas reinterpoladas no ângulo (giro máximo ~3°/quadro); na virada da entrada (3,5–7 s) inclinação e foco seguem curva suave, sem a queda brusca da câmera (Elias, 06/12/2026); modo `giro` lista os quadros de giro rápido; hall do prédio fora da porta é só cenário |
| Walkthrough parte 2 | [walkthrough_moveis.py](walkthrough_moveis.py) (via `WALK_EXTRA`) sobre o mesmo trajeto: a câmera desacelera, vai ao móvel em 1,8 s, portas e gavetas abrem e fecham com os movimentos gravados do CAD por [amostrar_movimentos.py](amostrar_movimentos.py) (somente leitura, `WALK_MOV`), e volta ao trajeto; 4897 quadros (204 s). Roteiro de Elias (06/12/2026): cozinha alto 8 s, lavanderia 4 s, banheiro 5 s; gavetas de baixo para cima, uma inteira de cada vez; portas de correr um lado inteiro, depois o outro; gavetão de vassouras, cesto da lavanderia e aéreo do canto do quarto; almofadas saem antes de abrir o baú e voltam depois de fechá-lo. Montagem: `montar_video.py ... 4897 23.3` (faixa a partir de 23,3 s, aberturas nas viradas da música) |
| Tempo | imagem 1080p/512 amostras ~0,5–1 min; quadro de vídeo 1080p/256 amostras ~15–30 s |

## Como rodar

```powershell
& "$env:LOCALAPPDATA/Programs/FreeCAD-1.1.4/bin/freecad.exe" ferramentas/render/exportar_glb.FCMacro
$B = "..\ferramentas_locais\blender_dl\blender-5.2.5-windows-x64\blender.exe"
& $B -b -P ferramentas/render/cena_apartamento.py -- "$env:TEMP\guedala_render\R55.glb" "..\ferramentas_locais" "$env:TEMP\guedala_render\apto" final
& $B -b "$env:TEMP\guedala_render\apto\Apartamento_R55.blend" -P ferramentas/render/animar_tomadas.py -- "$env:TEMP\guedala_render\apto" final T02,T03
```

Saídas (`.glb`, `.blend`, PNG, MP4) ficam fora do git. Só imagem ou vídeo aprovado por Elias entra no projeto (em `06_Entregas/` se for enviado).

## Do projeto × ilustrativo

| Do projeto (CAD/decisões) | Ilustrativo (só no render) |
|---|---|
| Geometria R55 de paredes, piso, marcenaria, TV, mesa, cadeiras Lina e equipamentos | Arestas boleadas (1,5–4 mm) e estofados arredondados |
| Cores do CAD/site: Arenza, Bonnie bege-claro, Sauge; Azul Petróleo no tom do projeto #294b51 (paleta R15, Elias, 06/12/2026: “acerte o tom definido no projeto”), com cor base calibrada para não sair verde sob a luz 3000 K | Bouclê procedural (a foto `wool_boucle` da Poly Haven é xadrez) |
| Tapete Almeidas 140×200 off-white, pelo baixo, sem franja (20/09/2026) | Posição do tapete (x 0,75–2,15; y 1,88–3,88 m); encaixe pendente |
| Cortina C2 Areia, aspecto linho, recolhida para o sofá, no ensaio de 7 cm de [Ajustes integrados](../../03_Ambientes/Sala_e_jantar/Ajustes_integrados.md): sofá avança 7 cm, cortina com envelope de 5 cm | Ondas do tecido, trilho, cenário **condicionado** à confecção/nicho reais; o CAD continua com o sofá na posição R55 |
| Mesa Berlin: tampo a 79 cm | Espessura visual de 25 mm (no CAD o tampo é plano, espessura desconhecida) |
| Janela: caixilho e vidro do CAD | Travessa central de correr e cor do alumínio |
| TV 50" e soundbar na posição do CAD, afastadas 7–8 cm do painel | Braços e placa de aço grafite até o painel (suporte real a escolher) |
| Fita 3000 K da TV | Sol de fim de tarde de dezembro (azimute 250°, 14°), vista de cidade genérica; paredes em off-white aproximado de Algodão Egípcio |
| Cozinha: Arenza, Azul Petróleo, granito Branco Itaúnas com faixa de 10 cm, cuba Dora 40 por baixo da pedra (40 × 34 cm, 18,5 cm de fundo, R60, [ficha](../../03_Ambientes/Cozinha/Cuba_torneira_e_tabua.md)), KE4GC, plafon e fita COB 3000 K; escorredor oculto (guardado no gabinete, Elias, 04/12/2026: “remove o escorredor de prato/copos de cima da bancada”) | Desenho de grelhas/queimadores do KE4GC, textura do granito, posição da fita sob o aéreo da pia e a prateleira do micro-ondas, potência das luzes |
| Quarto: cama viúva 128 × 188 × 64 com baú ([Quarto](../../03_Ambientes/Quarto_e_portas/README.md)), cabeceira estofada, roupeiro e aéreos do CAD; a queen futura fica oculta | Edredom e peseira (simulação de tecido), travesseiros, arandelas brancas (fundo a 1,13 m, acima da gaveta de cima do roupeiro aberta; Elias, 06/12/2026), fita 3000 K sob o aéreo da cabeceira; sem almofada nem planta (Elias, 05/12/2026) |
| Escritório ([README](../../03_Ambientes/Escritorio/README.md)): bancada Arenza, gavetas, aéreo, monitores, notebook, TV Samsung 43, prateleira alta e cadeira do CAD; sofá-cama Daiane em suede cinza-claro, cadeira Ercathe em mesh preta | Volumes do CAD sem detalhe de produto; plafon e fita sob o aéreo em 3000 K, indireta azul-petróleo atrás da TV (iluminação com cores, equipamentos pendentes); livros na prateleira alta (sem o catálogo de 32 cm, que passava da borda) |
| Banheiro ([README](../../03_Ambientes/Banheiro/README.md)): cuba Deca Slim 40 × 30 × 13,5 de apoio, Arion Black, Branco Itaúnas, gabinete suspenso, espelheiro, box Livo, Sauge nas duas paredes do box, Travertino Greige, vaso e ducha do CAD; L02 teto 3000 K, espelho 4000 K, indireta 3000 K | Cuba oca e válvula modeladas sobre a caixa do CAD; potência e posição das luzes; perfis e chuveiro em preto fosco |
| Lavanderia ([README](../../03_Ambientes/Lavanderia/README.md)): pedra contínua Branco Itaúnas com tanque esculpido 38 × 35 × 20 cm no lugar da reserva do CAD, LG VC4, cesto P14, aéreo, Rinnai E21, air fryer, lixeira; plafon 3000 K | Bica preta ilustrativa (Telca Flex não modelada no CAD); posição do plafon (pendente com o varal) |
| — | Decoração: almofadas de linho, manta (simulação de tecido), suculenta pequena na prateleira alta da TV (Elias, 04/12/2026: “quero q ele seja bem pequeno”), livros, vaso, porta-retrato, quadro abstrato, bowl com maçãs; na cozinha, panela grafite, tábua de madeira e dois limões |

Eixos do modelo: −Y ≈ 243° (janela da sala), +X ≈ 153° (banheiro). O vidro deixa passar a sombra do sol (vidro fino). Na iluminação, o sol de meio-dia do HDRI é cortado (valores acima de 2); a câmera vê a cidade inteira.

## Pendências e perguntas

- Espessura real do tampo da Berlin (ficha do fabricante) para trocar os 25 mm visuais.
- Luminária Jurerê da sala (escolhida) ainda não modelada: falta a altura do produto.
- Lina, Bonnie e eletrodomésticos são os volumes do CAD, agora arredondados; modelos detalhados só se Elias quiser mais fidelidade aos produtos.

## Próximos passos

1. Elias avalia as imagens dos cômodos e as tomadas T01–T06.
2. MP4 publicado (site e Release): [06_Entregas/Video](../../06_Entregas/Video/README.md); [montar_video.py](montar_video.py) junta thumbnail de abertura, trilha sincronizada e capa.
3. Montagem final com música e títulos (DaVinci Resolve grátis).
