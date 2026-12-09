# Relatório de mudança do modelo

Gerado por `verificar_modelo.py` em 09/12/2026 00:40. Revisão `R55`. SHA256 `e748bdd867a6` → `c7b96fbe5e26`.

**Aprovação de Elias:** Elias, 08/12/2026: "A, bordas azuis" (bordas do recorte do nicho do P10 em Azul Petróleo) e "dps de finalizado atualiza o site [...] deixa tudo atualizado e documentos e sobe pro github"

## Resumo

| | Base anterior | Agora |
|---|---:|---:|
| Objetos | 6228 | 6228 |
| Expressões | 8287 | 8287 |
| Formas ativas | 1208 | 1208 |
| Peças com geometria própria inválida | 0 | 0 |
| Contêineres com forma montada inválida (informativo) | 10 | 10 |
| Cenários de movimento | 106 | 106 |

## Aparência alterada (1)

- `LateralNicho_Peca324`: cor EDF2F3 → EDF2F3, transparência 0 → 0%

## Como usar

1. Leia as seções acima. Cada mudança listada foi pedida e é a esperada?
2. Só com a aprovação dele: `python ferramentas/verificar_modelo/verificar_modelo.py --completo --atualizar-base --aprovado-por "Elias, dd/mm/aaaa: o que aprovou"`.
3. Commite a base, este relatório, `current_release.json` (SHA) e o `ESTADO_ATUAL.md` juntos.
