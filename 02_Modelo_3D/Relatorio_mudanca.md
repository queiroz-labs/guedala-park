# Relatório de mudança do modelo

Gerado por `verificar_modelo.py` em 06/12/2026 14:00. Revisão `R55`. SHA256 `ba7fa33fde46` → `096ca4879e9f`.

**Aprovação de Elias:** Elias, 06/12/2026: aprovou os dois apoios celular/oculos 20x15 cm (18 mm, Arenza) na parede da cabeceira, topo a 69 cm

## Resumo

| | Base anterior | Agora |
|---|---:|---:|
| Objetos | 6222 | 6224 |
| Expressões | 8279 | 8279 |
| Formas ativas | 1206 | 1208 |
| Peças com geometria própria inválida | 0 | 0 |
| Contêineres com forma montada inválida (informativo) | 10 | 10 |
| Cenários de movimento | 106 | 106 |

## Objetos novos (2)

- `ApoioCama_Armario` Apoio celular/oculos - lado do guarda-roupa - 20x15 cm - proposta (Elias 06/12/2026)
- `ApoioCama_Janela` Apoio celular/oculos - lado da janela - 20x15 cm - proposta (Elias 06/12/2026)

## Geometria alterada (3)

- `Ambiente_quarto`: volume 2140748000.0 → 2141821819.467 mm³
- `ApartamentoR34`: volume 16766917295.912 → 16767725098.559 mm³
- `Elementos_Quarto`: volume 2140748000.0 → 2141821819.467 mm³

## Como usar

1. Leia as seções acima. Cada mudança listada foi pedida e é a esperada?
2. Só com a aprovação dele: `python ferramentas/verificar_modelo/verificar_modelo.py --completo --atualizar-base --aprovado-por "Elias, dd/mm/aaaa: o que aprovou"`.
3. Commite a base, este relatório, `current_release.json` (SHA) e o `ESTADO_ATUAL.md` juntos.
