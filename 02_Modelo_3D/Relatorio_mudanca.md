# Relatório de mudança do modelo

Gerado por `verificar_modelo.py` em 07/12/2026 21:36. Revisão `R55`. SHA256 `096ca4879e9f` → `e748bdd867a6`.

**Aprovação de Elias:** Elias, 07/12/2026: "aprovo nicho do p10" (nicho aberto de 28 cm na faixa de baixo do aéreo C; portas laterais acima)

## Resumo

| | Base anterior | Agora |
|---|---:|---:|
| Objetos | 6224 | 6228 |
| Expressões | 8279 | 8287 |
| Formas ativas | 1208 | 1208 |
| Peças com geometria própria inválida | 0 | 0 |
| Contêineres com forma montada inválida (informativo) | 10 | 10 |
| Cenários de movimento | 106 | 106 |

## Objetos novos (4)

- `LateralNicho_Peca324` P10_Lateral_direita022_324
- `LateralNicho_Peca325` P10_Lateral_esquerda006_325
- `RecorteNicho_Peca324` P10_recorte_nicho_Peca324
- `RecorteNicho_Peca325` P10_recorte_nicho_Peca325

## Posição alterada (13)

- `CanecoComumR009`: (-22.5, 18, 937) → (-22.5, 18, 739) (Δ 198.0 mm)
- `CanecoComumR011`: (22.5, 18, 937) → (22.5, 18, 739) (Δ 198.0 mm)
- `CanecoComumR046`: (-22.5, 18, 508) → (-22.5, 18, 409) (Δ 99.0 mm)
- `CanecoComumR047`: (22.5, 18, 508) → (22.5, 18, 409) (Δ 99.0 mm)
- `DobradicaComumR008`: (-18, 57, 80) → (-18, 57, 278) (Δ 198.0 mm)
- `DobradicaComumR010`: (-529, 57, 80) → (-529, 57, 278) (Δ 198.0 mm)
- `DobradicaComumR046`: (-18, 57, 509) → (-18, 57, 608) (Δ 99.0 mm)
- `DobradicaComumR047`: (-529, 57, 509) → (-529, 57, 608) (Δ 99.0 mm)
- `Folha008`: (-2, -0, 1) → (-2, -0, 199) (Δ 198.0 mm)
- `Folha009`: (-545, -0, 1) → (-545, -0, 199) (Δ 198.0 mm)
- `MinifixR14_P10_`: (0, 0, 0) → (0, 50, 0) (Δ 50.0 mm)
- `MinifixR14_P10_002`: (0, 0, 0) → (0, 50, 0) (Δ 50.0 mm)
- `Peca327`: (-529, 20, 0) → (-529, 70, 0) (Δ 50.0 mm)

## Geometria alterada (22)

- `CanecoComumR009`: volume 12507.466 → 12507.466 mm³
- `CanecoComumR011`: volume 12507.466 → 12507.466 mm³
- `CanecoComumR046`: volume 12507.466 → 12507.466 mm³
- `CanecoComumR047`: volume 12507.466 → 12507.466 mm³
- `DobradicaComumR008`: volume 36256.336 → 36256.336 mm³
- `DobradicaComumR010`: volume 36256.336 → 36256.336 mm³
- `DobradicaComumR046`: volume 36256.336 → 36256.336 mm³
- `DobradicaComumR047`: volume 36256.336 → 36256.336 mm³
- `Folha008`: volume 4909381.603 → 3945319.603 mm³
- `Folha009`: volume 4909381.603 → 3945319.603 mm³
- `FrenteComumR004`: volume 4909381.603 → 3945319.603 mm³
- `FrenteComumR005`: volume 4909381.603 → 3945319.603 mm³
- `FurosComunsR004`: volume 37522.397 → 37522.397 mm³
- `FurosComunsR005`: volume 37522.397 → 37522.397 mm³
- `MinifixR14_P10_`: volume 2474.004 → 2474.004 mm³
- `MinifixR14_P10_002`: volume 2474.004 → 2474.004 mm³
- `Modulo009`: volume 45511457.756 → 42767033.756 mm³
- `Moveis`: volume 1380467907.961 → 1377723468.612 mm³
- `P10`: volume 45560937.839 → 42816513.839 mm³
- `Peca327`: volume 2869776.0 → 2409876.0 mm³
- `Peca332`: volume 4946904.0 → 3982842.0 mm³
- `Peca333`: volume 4946904.0 → 3982842.0 mm³

## Aparência alterada (2)

- `Peca324`: cor EDF2F3 → EDF2F3, transparência 0 → 0%
- `Peca325`: cor 514B29 → 514B29, transparência 0 → 0%

## Visibilidade alterada (2)

- `Peca324`: visível → oculto
- `Peca325`: visível → oculto

## Expressões alteradas (6)

- `Folha008`: 9 → 10 expressões
- `Folha009`: 9 → 10 expressões
- `Peca327`: 8 → 9 expressões
- `Peca329`: 5 → 6 expressões
- `Peca332`: 6 → 6 expressões
- `Peca333`: 7 → 7 expressões

## Como usar

1. Leia as seções acima. Cada mudança listada foi pedida e é a esperada?
2. Só com a aprovação dele: `python ferramentas/verificar_modelo/verificar_modelo.py --completo --atualizar-base --aprovado-por "Elias, dd/mm/aaaa: o que aprovou"`.
3. Commite a base, este relatório, `current_release.json` (SHA) e o `ESTADO_ATUAL.md` juntos.
