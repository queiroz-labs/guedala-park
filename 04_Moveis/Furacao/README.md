# Furação relativa às peças — nominal/proposta

| Entrega | Consulta |
|---|---|
| 251 IDs, 20 móveis | [Índice por peça e face](index.html), CSV `Pxx-coordenadas.csv` |
| Conectores dos 20 móveis | [Mapa por encontro](Mapa_conectores.csv) |
| Dados ausentes e operações descritivas preservadas | [Pendências](Pendencias.csv) |
| Dimensões e acabamento por ID | [Painéis](Paineis.csv) |
| Contagens e SHA256 das fontes | [Resumo](Resumo.json) |

Gerar: `python -B ferramentas/estudos/gerar_furacao.py`. Entradas alternativas: `--pecas DIR`; saída de ensaio fora do projeto: `--saida DIR`. Biblioteca padrão, sem abrir FCStd. Cada CSV usa `;`, UTF-8 com BOM, mm; vazio significa **parâmetro a confirmar**, nunca zero. `situacao` distingue posição proposta de usinagem incompleta. ID do furo = `peça/face/x×y` em mm (ex.: `PecaBancoR16/A/1730x76`): não muda quando outro móvel ganha furos; furo deslocado ganha ID novo. 2.370 centros com Ø/profundidade preenchidos (regenerados na R55 em 01/12/2026; +84 da gaveta baixa P08, demais coordenadas idênticas, só IDs renumerados), todos em situação **catálogo de referência, SKU a confirmar**. Não equivalem a programa de máquina: 224 passagens Confirmat ainda exigem perfil/batente de escareado Ø10, além das operações sem centros. Há centros em 151 peças; 100 ficam sem centros, com pendências por ID. Cobertura de inventário não equivale a cobertura completa de usinagem.

## Origem e parâmetros

- Carcaça: canto mínimo dos eixos C/L identificados no campo `origem`. A na menor coordenada da espessura e B na maior; B conserva os eixos, sem espelhamento de vista. `topo-C0/C1/L0/L1`: canto da aresta; x ao longo da aresta, y pela espessura desde A. `gx/gy/gz` e normal para dentro da chapa permitem confrontar pares e trajetórias em 3D nominal.
- Portas: origem e eixos específicos do mapa histórico de canecos; x na largura, y na altura. A interna. Não confundir C (maior dimensão de corte) com largura da porta. Centros mantêm margens de borda inferior/superior; intermediários redistribuídos. Conferir mão e fita na primeira folha.
- Contatos: recomputados com caixas já exportadas em `Geometria.json`, somente peças atuais retangulares, estacionárias e correspondentes aos CSVs. Não se abriu o modelo. São **228 contatos**, distintos dos 171 históricos e dos 80 contatos R00; não somar as listas. Cada contato tem um ID, dois painéis e sua condição. Contato não comprova necessidade nem resistência da ligação. Peças especiais, gavetas, tampas e interfaces ausentes ficam na lista de pendências.
- Regra R00: dois até 400 mm, três até 700 mm, `ceil(contato/350)+1` acima. Mantida a implementação vigente de R00. Demais encontros candidatos usam Minifix, fundo usa Confirmat; face a face exige detalhe próprio. Quantidade condicional não é compra. Quantidades históricas de 52 Minifix não são somadas ao novo mapa: a comparação será explícita.
- Distribuição proposta: recuo 60 mm; reserva adicional 32 mm para cavilha. Passo `(contato−152)/(n−1)`. Pilotos na face oposta de divisória deslocados16mm **junto com o par**; cavilha fica32mm após o conector (P20 J019:20mm). Correções locais por junta: P04 J004/J006 +16mm; P07 J002 −44mm e J005 −28mm. Todos são deslocamentos ao longo da linha de conectores. São parâmetros de projeto, não exigência de catálogo; verificar conflitos antes de adotá-los.

O arquivo [regras dimensionais](../Dependencias/regras.json) governa envelopes, não o C×L de cada peça. O gerador relê os CSVs a cada execução. Se uma mudança perder a correspondência com a topologia exportada, registra pendência em vez de esticar caixas e inventar alinhamentos. A regeneração completa depende de reexportar a topologia das peças alteradas; essa dependência permanece explícita. Não há promessa de recalcular automaticamente painéis a partir de paredes ou tetos.

## Fontes e limites de catálogo

- Blum 71B3550 parafusada: [catálogo p.76](https://publications.blum.com/2024/catalogue/en/76/); caneco e flange [p.77](https://publications.blum.com/2024/catalogue/en/77/). Canecos 35×13 dos mapas documentais; padrão da flange 45/9,5. Pilotos 2,7×8, broca M01.ZZ03.01 e parafuso 609.1500: [p.160](https://publications.blum.com/2024/catalogue/en/160/).
- Base 173H7100 [p.152](https://publications.blum.com/2024/catalogue/en/152/): 37 mm da frente **do apoio**, dois centros ±16 mm da linha montada. ID/face e transferência da porta ao apoio continuam pendentes; não criar furos no apoio errado.
- Minifix15: Häfele262.26.034 para18mm, Ø15×13,5 (+0,5 de tolerância do catálogo), A9; [p.294](https://files.hafele.co.uk/catalogfiles/www/14CFC294.pdf). Pino S100262.28.920, rosca8, B34 e passagem **Ø7 em todo o mapa**, [p.299](https://files.hafele.co.uk/catalogfiles/www/14CFC299.pdf). Topo Ø7 até centro B34. Piloto direto Ø5×8,5: batente **derivado**, rosca8+0,5 de fundo proposto, não profundidade tabelada.
- Confirmat7×50: referência Häfele264.42.190 [FF2.45](https://hafelethailand.com/wp-content/uploads/2025/12/02-connector-technology-shelf-supports.pdf). Broca001.22.485 [p.416A](https://files.hafele.co.uk/CatalogFiles/www/14CFC416A.PDF): primeiro estágioØ5 cego no topo; segundoØ7 passante na face; escareadoØ10 na **face exterior**, oposta ao contato. Topo35mm é batente proposto `50−18+3`, com3mm de fundo para ponta; a página não tabela esse batente. Face18mm passante intencional, sinalizado no CSV; continua reprovando qualquer outro furo cego com reserva≤3mm. **Perfil/ângulo e batente do escareado permanecem parâmetros a confirmar nos203 pontos**, não se inventou profundidade numérica para essa suboperação.
- Cavilha8×30: Häfele267.82.230 [FF2.55](https://hafelethailand.com/wp-content/uploads/2025/12/02-connector-technology-shelf-supports.pdf). Método de partilha: guia oficial Wolfcraft *Wood joints* p.6, disponível em [Wood Joinery](https://www.wolfcraft.com/en/diy-projects/hobby-workshop/wood-joinery): face até2/3 da chapa; restante no topo+2–3mm para cola. Proposta calculada em18mm: faceØ8×12, topoØ8×20, soma32 para cavilha30+2 de folga. É método aplicado ao catálogo dimensional, não receita Häfele específica para MDF. Material da cavilha, cola e ajuste da broca precisam do SKU/oficina.
- Corrediças: laterais FGVTN TN H45 Slow 500/400 (Elias, 01/12/2026: “FGVTN TN H45 Slow”) nas listas de ferragens; fixação lateral sistema 32 mm, centros pelo produto recebido. Gabaritos das ocultas FGVTN500/MOVENTO400 superados: sem furos traseiros nem engates. Não atribuir profundidade de caneco a corrediça.
- Espelheiro: oito furos Ø5 nos níveis documentados 244/488 e recuos 20/86; profundidade 8,5 proposta. Não são linha System32. Passo32 de uma linha nova exige início/fim e recuos; não converter prateleiras fixas em removíveis para preencher tabela.

Os SVGs têm uma face por arquivo e lista de centros/IDs; círculo tracejado representa Ø ainda desconhecido. O site usa sua lista explícita de documentos e ativos; esta entrega é incluída nessa lista, sem substituir os CSVs descritivos R15.

## Escopo preservado

Suspensão de aéreos, ancoragem, cargas de uso, teto, micro-ondas T05 e rodízios P08 não foram refinados. Perguntas de oficina/RT permanecem nas fontes. Não houve leitura nem alteração do FreeCAD. A pasta `06_Entregas/Fichas_fabricacao/Execucao_ate_07h_2026-10-25/` foi apenas sinalizada ao usuário; não apagada nem movida.

## Conferência e montagem

[Relatório e dez ocorrências prioritárias](Conferencia.md) · [portas e dobradiças](Portas.csv) · [sequência proposta dos 20 móveis](Montagem.csv).

Executar `python -B ferramentas/estudos/conferir_furacao.py`: **0 conflitos geométricos e 77 restrições de acesso**, todas na ordem de `Montagem.csv`, sem ciclo: resultado **APROVADO COM SEQUÊNCIA DE MONTAGEM** (critério de Elias, 01/12/2026: “Sim, fazer os dois”; ainda sem montagem em seco). 67 são Minifix das laterais atrás de gavetas (P01 29, P16 24, P06 14): apertar a carcaça antes de corrediças e gavetas; na manutenção, retirar a gaveta. Apoio interno P04 `ApoioOpostoR001` com acesso invertido para a outra face Branco TX (−4). As outras 10 (P04 base/tampo, P03 base/tampo, P20 frente) ficam por ordem: inverter exporia o corpo do Minifix em face visível (base limpa dos aéreos, 25/10) ou junto ao teto. P08 J001 recebe +16 mm para não cruzar a passagem das laterais da gaveta baixa. [Antes/depois](Antes_depois.json) (registro de 25/10; IDs `F0xxxx` daquela geração, anteriores ao ID por posição): antes3 sobreposições/distâncias+43 acessos; ao completar as profundidades aparecem mais20 cruzamentos; depois de corrigir somente parâmetros, sobram os37 acessos. Não somar restrição de ferramenta a interseção de madeira nem supor que todas foram resolvidas. Portas: quantidade de dobradiças por altura e peso (Blum p.718, dados para largura 600 mm); a regra antiga largura ≥ altura não tinha base no catálogo e foi removida (Elias, 01/12/2026: “Sim, remover”); as quatro portas P04 de 440 × 306 mm, 1,7 kg, com 2 dobradiças, ficam dentro do gráfico. Quatorze testes em `python -B ferramentas/estudos/test_furacao.py` incluem passagem intencional sem exceção genérica e integração dos pares.

P20 PecaBancoR16/A/1730x76 em PecaBancoR16 passa de(1730;92) para(1730;76); PecaBancoR16/A/1720x91 fica(1720;91), distância nominal entre bordas6,53mm. A distribuição dos pares e cavilhas foi conferida novamente. P17 tinha **oito**, não43, acessos em ApoioComumR001/ApoioOpostoR18. Os corpos passam das faces encostadas para as opostas livres (pino permanece A9): unir o par de divisórias, apresentar horizontais, apertar pelas faces livres, fechar fundo e instalar frentes por último. **Proposta com aparência/tampas a confirmar**, sem mudar peças. Se o corpo nessas faces não for aceito, alternativa é Confirmat+cavilha/cola nas quatro juntas; não foi adotada automaticamente.

Nos demais móveis, Montagem.csv lista os 77 apertos que antecedem gavetas/travessas/fechamentos. A sequência é proposta parcial: encaixe, estabilidade e retirada da ferramenta exigem montagem em seco. Alertas ficam visíveis. Bases37/32, System32 e corrediças ainda sem centros não foram verificadas espacialmente; 100 painéis sem centros não entram nas 2.370 posições. Dado numérico completo não significa cobertura completa. A revisão da conferência passou a exigir margem interna entre faces distintas: havia4 pares no P07 abaixo3mm (0,518/1,516mm), corrigidos pelos deslocamentos finais J002−44/J005−28. [Comparação](Antes_depois.json). Critérios: margem3mm em todas as faces, tolerância de par±0,5mm, ferramenta raio10/curso100, todos propostos.

## Cotação e horas

[Quantitativos e diferenças R44](Quantitativos.md) · [ferragens por móvel](Ferragens_por_movel.csv) · [totais por família](Ferragens_totais.csv) · [comparação R44](Comparacao_R44.csv) · [fita por peça](Fita_por_peca.csv) · [fita por cor](Fita_por_cor.csv) · [horas por tipo/móvel](Horas_furacao.csv).

Gerar: `python -B ferramentas/estudos/quantificar_furacao.py`. Inventário físico vem de hardwareRows; decisões descritivas não são uma segunda compra. Teste documental/idempotência: `python -B ferramentas/estudos/test_quantitativos_furacao.py`. Cenário:52 dobradiças/bases/limitadores,7 pares FGVTN500 e2 MOVENTO400;316 Minifix,207 Confirmat,527 cavilhas condicionais, com componentes e kits sem duplicação. O novo mapa propõe8 Minifix no P19 contra12 documentais: reconciliar o fundo antes de adotar; a regra genérica não substitui o detalhe específico.

Fita: **176,88 m de bordas retas propostas; 194,57 m com 10% de perda** (R55, 01/12/2026), por cor e espessura da fita em Fita_por_cor.csv. Portas/frentes4 bordas, fita1mm; caixa/prateleira/apoios frontal visível0,45mm; fundos nenhuma; aparentes bordas expostas propostas, P13 frente+laterais. Caixas de gaveta borda superior; cavas/recortes não calculados. **Regra proposta, a confirmar com Elias/oficina**, incluindo espessuras e perda;26 IDs sem regra geométrica suficiente ficam sem metragem. Nenhum mapa C0/C1/L0/L1 confirmado; direções frontais propostas por módulo no script, P02 emL pendente. Não confundir soma calculada parcial com compra completa nem com os 479,69 m de perímetros de envelopes.

[Cenários por móvel](Cenarios_conectores_por_movel.csv) · [totais](Cenarios_conectores_totais.csv) · [política de cada junta](Politica_desmontagem.csv) · [horas alternativas](Horas_alternativa.csv). Cenário vigente do estudo:316 Minifix/207 Confirmat/527 cavilhas,18,23–42,76h. Alternativa **não adotada**:89 Minifix/434 Confirmat/527 cavilhas,15,81–37,58h. Propõe desmontagem P01/P17/P19; demais juntas Confirmat+cavilha/cola.227 conjuntos convertidos no quantitativo,181 com centros;46 sem centros não ganham horas inventadas. Mesmas taxas por tipo, preparação recalculada por face, sem cola/montagem. Exige confirmar transporte, acesso exterior e aparência das cabeças; não é auditoria espacial alternativa. Não se alterou o mapa de316.

Limitador86:52 mantidos, um em cada dobradiça das portas que receberem o recurso. Produto70T3553 [Blum p.76](https://publications.blum.com/2024/catalogue/en/76/); quantidade pela [regra oficial de montagem](https://ea.blum.com/en/opening-angle-stops-for-110-and-107-hinges/), artigo sem paginação. P19:12 documentais versus8 no mapa, diferença−4 associada ao fundo classificado Confirmat; detalhe preservado como divergência, sem troca decidida. Orçamento R44 preservado.

**Perguntas para Elias:** manter316 Minifix ou escolher a alternativa89/434? Confirmar regra de fita1/0,45mm e10% de perda? No P19, manter o detalhe12 ou estudar8+Confirmat no fundo? A pergunta de folga10mm e os impactos estão em [Dependências](../Dependencias/README.md).

## Dados completos fora do git

[Estudo de precedências e centros de 28/10](Sequencia_e_centros.md): 77 restrições ordenadas nos 20 móveis (R55, 01/12/2026), zero ciclos, zero trocas necessárias no grafo. Permanecem 2.370 centros, 77 alertas estáticos e nenhuma porta fora da faixa. Novos centros dependem das referências e IDs de apoio registrados no estudo; nenhuma coordenada ou ferragem foi alterada. Documento inclui fontes, perguntas, testes, comando de reprodução e hashes dos dados externos.

`Conflitos.csv` e `Distancias.csv` não são ativos do site nem fontes necessárias da cadeia. Foram retirados do git conforme AGENTS4b; o resumo e as dez ocorrências prioritárias permanecem em Conferencia.md/JSON. Regenerar em pasta externa:

`python -B ferramentas/estudos/conferir_furacao.py --detalhes C:/Temp/gp-furacao`

Código 1 só quando REPROVADO (conflito geométrico, parâmetro incompleto ou ciclo na montagem). O comando padrão não cria essas tabelas dentro do projeto; `--saida` externa recebe também os relatórios. UTF-8 com BOM, separador ponto e vírgula, CRLF canônico; hashes do cenário atual, margem3mm, ferramenta raio10/curso100:

| Arquivo externo | SHA256 |
|---|---|
| Conflitos.csv | `ce67bf632b0cd0cdcdad9155d6aa2cc2cf17b3805699a4205a08da75cd157f1c` |
| Distancias.csv | `32b23a700cfac57de92a9db96b6cbadd629142b42dffad46b1ab0dccbb9c6687` |

A cadeia recalcula a referência de conflitos em memória a partir dos CSVs de coordenadas, sem depender de tabela completa versionada. Os SVGs, coordenadas e pequenos relatórios usados pelo site continuam presentes. Ao mudar parâmetros, regenerar e atualizar estes hashes; não reutilizar o hash antigo como validação de outro cenário.
