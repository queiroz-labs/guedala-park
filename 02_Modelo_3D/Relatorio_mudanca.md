# Relatório de mudança do modelo

Gerado por `verificar_modelo.py` em 04/12/2026 23:46. Revisão `R55`. SHA256 `4a9026956aa4` → `2ef5b71f31b5`.

**Aprovação de Elias:** Elias, 04/12/2026: “Aprovo” — faixa Arenza de fechamento entre o forno e a grelha superior (P07_Faixa_Fechamento_Forno)

## Resumo

| | Base anterior | Agora |
|---|---:|---:|
| Objetos | 6221 | 6222 |
| Expressões | 8279 | 8279 |
| Formas ativas | 1207 | 1208 |
| Peças com geometria própria inválida | 0 | 0 |
| Contêineres com forma montada inválida (informativo) | 10 | 10 |
| Cenários de movimento | 106 | 106 |

## Objetos novos (1)

- `P07_Faixa_Fechamento_Forno` P07 — faixa frontal entre o forno e a grelha

## Geometria alterada (3)

- `Modulo006`: volume 34615562.539 → 35774757.878 mm³
- `Moveis`: volume 1379308707.799 → 1380467907.961 mm³
- `P07`: volume 34615562.539 → 35774757.878 mm³

## Como usar

1. Leia as seções acima. Cada mudança listada foi pedida e é a esperada?
2. Só com a aprovação dele: `python ferramentas/verificar_modelo/verificar_modelo.py --completo --atualizar-base --aprovado-por "Elias, dd/mm/aaaa: o que aprovou"`.
3. Commite a base, este relatório, `current_release.json` (SHA) e o `ESTADO_ATUAL.md` juntos.
