# Relatório de mudança do modelo

Gerado por `verificar_modelo.py` em 05/12/2026 00:47. Revisão `R55`. SHA256 `2ef5b71f31b5` → `ba7fa33fde46`.

**Aprovação de Elias:** Elias, 05/12/2026: “Aprovo” — escorredor oculto sobre a bancada da cozinha, guardado no gabinete (Peca150, Peca151)

## Resumo

| | Base anterior | Agora |
|---|---:|---:|
| Objetos | 6222 | 6222 |
| Expressões | 8279 | 8279 |
| Formas ativas | 1208 | 1206 |
| Peças com geometria própria inválida | 0 | 0 |
| Contêineres com forma montada inválida (informativo) | 10 | 10 |
| Cenários de movimento | 106 | 106 |

## Geometria alterada (3)

- `Ambiente_cozinha`: volume 248277330.0 → 246581530.0 mm³
- `ApartamentoR34`: volume 16767903527.229 → 16766917295.912 mm³
- `Elementos_Cozinha`: volume 248277330.0 → 246581530.0 mm³

## Aparência alterada (2)

- `Peca150`: cor 2E2D28 → 2E2D28, transparência 0 → 0%
- `Peca151`: cor 2E2D28 → 2E2D28, transparência 0 → 0%

## Visibilidade alterada (2)

- `Peca150`: visível → oculto
- `Peca151`: visível → oculto

## Como usar

1. Leia as seções acima. Cada mudança listada foi pedida e é a esperada?
2. Só com a aprovação dele: `python ferramentas/verificar_modelo/verificar_modelo.py --completo --atualizar-base --aprovado-por "Elias, dd/mm/aaaa: o que aprovou"`.
3. Commite a base, este relatório, `current_release.json` (SHA) e o `ESTADO_ATUAL.md` juntos.
