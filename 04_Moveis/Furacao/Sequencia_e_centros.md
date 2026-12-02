# Frente 2 — precedências e centros, 28/10/2026

Estudo documental, regenerado na R55 em 01/12/2026: **81 restrições ordenadas, zero ciclos nos 20 móveis, mínimo de trocas no grafo = 0**. [Sequenciador](../../ferramentas/estudos/sequenciar_furacao.py): instalar ambos os painéis → apertar conjunto → instalar bloqueador. P01/P03/P04/P06/P16/P20 têm respectivamente 29/2/8/14/24/4 restrições. Demais: nenhuma restrição detectada, sem cobertura integral demonstrada. Encaixe/estabilidade/retirada da ferramenta exigem montagem em seco. Coordenadas/conectores preservados.

Antes → depois: **2.370 → 2.370 centros; 0 → 0 conflitos geométricos; 81 → 81 alertas estáticos; 4 → 0 portas fora da faixa** (regra largura ≥ altura removida, sem base no catálogo Blum). Auditor permanece REPROVADO. Busca exata retorna trocas mínimas propostas em ciclos; ciclo sem aresta removível informa impossibilidade.

Novos centros continuam bloqueados pelas fontes vigentes, não por medida do apartamento:

- Corrediças laterais FGVTN TN H45 Slow 500/400 (Elias, 01/12/2026): quais centros, altura por gaveta e largura de instalação? A página oficial dá só sistema 32 mm e parafuso Ø3,5; gabarito do produto recebido.
- Base173H7100: qual transformação local→montado de cada folha e respectivo ID/face de apoio? O mapa histórico fornece eixos locais; Geometria.json fornece somente caixas, insuficientes para transferir a linha sem espelhamento presumido.
- System32: quais início/fim e recuos nas prateleiras já reguláveis? Os oito pontos P19 em244/488 e20/86 permanecem; nenhuma linha nova foi inventada nem prateleira fixa convertida.

Fontes: [catálogos e páginas no README](README.md#fontes-e-limites-de-catálogo); technical-r14.json, hinge-drilling-maps.json, fichas e Geometria.json atuais. Nomes históricos não indicam revisão do modelo. Perguntas requerem desenho/catalogação, não escolha estética.

Reproduzir fora do git: `python -B ferramentas/estudos/sequenciar_furacao.py --saida ../outputs/Furacao_sequencia`. SHA256: Ordem_eventos.csv `3157693044c40d54eebe5a53486d2e6fb9c83e6651e9113c63cffdfdaefdcf84`; Arestas.csv `84bb63e510d8296198dff170278cadd41a39fb935ec8ae56249006377ffd91c2`; Ciclos.json `a5338d955b09046ec0b16f3a9625b7955c763aae07dc722e474e6078745f932f`. Resumo_montagem.json registra hashes das entradas. Testes: `python -B ferramentas/estudos/test_sequenciar_furacao.py` (6, inclusive comparação exaustiva de64 grafos); `test_furacao.py` (14). Ambos passam; conferência conserva código1 esperado.

