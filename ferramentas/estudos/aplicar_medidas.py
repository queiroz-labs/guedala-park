"""Comando único do dia das chaves: medidas reais -> diagnóstico e plano de aplicação.

Entrada: CSV de medidas (modelo em ferramentas/estudos/modelos/medidas_reais_modelo.csv),
guardado FORA do repositório. Saída: pasta externa nova com os relatórios de
medidas_chaves.py e um Plano_de_aplicacao.md com os arquivos afetados e os comandos,
em ordem, para atualizar site, fichas, pranchas, orçamento e FreeCAD.
Não altera nada versionado: aplicar é decisão de Elias, passo a passo.
"""
# MEDIDAS: nao se aplica - orquestra scripts que recebem a medida real de entrada
import argparse
import csv
import os
import subprocess
import sys
from collections import Counter
from pathlib import Path

sys.dont_write_bytecode = True
for stream in (sys.stdout, sys.stderr):
    stream.reconfigure(encoding='utf-8')
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'ferramentas/estudos'))
from importar_medidas_site import external  # recusa pasta dentro do repositório

ACIONAVEIS = ('revisar', 'atenção', 'atencao', 'fora_do_esperado')


def rodar(args, saida):
    cmd = [sys.executable, '-B', str(ROOT / 'ferramentas/estudos/medidas_chaves.py'),
           '--entrada', str(args.entrada), '--saida', str(saida / 'Relatorios'), '--modo', args.modo]
    if args.tolerancias:
        cmd += ['--tolerancias', str(args.tolerancias)]
    if args.datum:
        cmd += ['--datum', str(args.datum)]
    env = dict(os.environ, PYTHONIOENCODING='utf-8')
    done = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, encoding='utf-8', errors='replace', env=env)
    if done.returncode:
        raise ValueError('medidas_chaves.py falhou: ' + (done.stderr or done.stdout).strip())
    return done.stdout.strip().splitlines()[-1]


def ler(path):
    with open(path, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f, delimiter=';'))


def resumir(saida):
    rel = saida / 'Relatorios'
    linhas = ler(rel / 'Impactos_medidas.csv')
    cont = Counter(r['classificacao'] for r in linhas)
    afetadas = [r for r in linhas if r['classificacao'] in ACIONAVEIS]
    moveis, fichas, pranchas = set(), set(), set()
    for r in afetadas:
        moveis.update(filter(None, r['moveis'].split('|')))
        fichas.update(filter(None, r['fichas'].split('|')))
        pranchas.update(filter(None, r['pranchas'].split('|')))
    pecas = ler(rel / 'Pecas_afetadas.csv') if (rel / 'Pecas_afetadas.csv').exists() else []
    return cont, afetadas, sorted(moveis), sorted(fichas), sorted(pranchas), pecas


def plano(saida, cont, afetadas, moveis, fichas, pranchas, pecas, resumo):
    nada = not afetadas
    L = ['# Plano de aplicação das medidas reais', '',
         f'Gerado por `ferramentas/estudos/aplicar_medidas.py`. Resumo do motor: `{resumo}`.', '',
         '## Diagnóstico', '', '| Classificação | Códigos |', '|---|---:|']
    L += [f'| {k} | {v} |' for k, v in sorted(cont.items())]
    L += ['', f'Móveis tocados por diferenças: {", ".join(moveis) or "nenhum"}.',
          f'Painéis a reabrir no corte: {len(pecas)} (`Relatorios/Pecas_afetadas.csv`).',
          f'Fichas: {len(fichas)}; pranchas: {len(pranchas)}. Perguntas ao RT: `Relatorios/Perguntas_RT.csv`.', '']
    if nada:
        L += ['Nenhuma diferença acionável (tudo ok ou sem medida). Nada a aplicar além de registrar o campo.', '']
    L += ['## Ordem de aplicação (cada passo só com ok de Elias; um assunto por commit)', '',
          '1. **Registrar o campo** (só as colunas de campo do índice):',
          '   `python -B ferramentas/estudos/importar_medidas_site.py --entrada <Medidas.json do celular>`',
          '   Commit: `07_Imovel/Medidas_e_impactos.csv` + relatório.',
          '2. **Recalcular dimensões e pranchas** em pasta externa e revisar:',
          '   `python ferramentas/medidas/recalcular.py --cenario <campo.csv> --saida <pasta externa>`',
          '   `python ferramentas/pranchas/gerar.py --cenario <campo.csv> --saida <pasta externa>`',
          '3. **Modelo FreeCAD** (somente com pedido explícito de Elias): ajustar pela interface gráfica, salvar,',
          '   `python ferramentas/verificar_modelo/verificar_modelo.py --completo --relatorio`, mostrar',
          '   `02_Modelo_3D/Relatorio_mudanca.md` a Elias. Só então `--atualizar-base --aprovado-por "Elias, dd/mm/aaaa: ..."`',
          '   (citação real, nunca inventada), no mesmo commit de `current_release.json` e `ESTADO_ATUAL.md`.',
          '4. **Fichas, pranchas e site**: editar a fonte e regenerar (`python -B ferramentas/site/construir.py`);',
          '   nunca editar HTML/PDF à mão.',
          '5. **Orçamento/cotação**: `Relatorios/Linhas_dependentes_medidas.csv` mostra o que depende de medida;',
          '   preço só muda quando o efeito no escopo for demonstrado; reserva de R$ 10 mil permanece separada.',
          '6. **Documentos**: README da área e `ESTADO_ATUAL.md` no mesmo commit; depois',
          '   `python ferramentas/verificar_tudo.py` e clone limpo com `--ci` antes do push.', '']
    if moveis:
        L += ['## Fichas e pranchas a regenerar', ''] + [f'- {p}' for p in fichas[:60]]
        if len(fichas) > 60:
            L.append(f'- … e mais {len(fichas) - 60}')
        L.append('')
    L += ['## Maiores diferenças', '']
    ordem = sorted(afetadas, key=lambda r: abs(float(r['delta'].replace(',', '.'))) if r['delta'].replace(',', '.').replace('.', '', 1).replace('-', '', 1).isdigit() else 0, reverse=True)
    for r in ordem[:20]:
        L.append(f"- `{r['codigo_medida']}` ({r['ambiente']}): nominal {r['nominal']} → medido {r['medido']} {r['unidade']}, Δ {r['delta']}; {r['classificacao']}; móveis {r['moveis'] or '-'}")
    (saida / 'Plano_de_aplicacao.md').write_text('\n'.join(L) + '\n', encoding='utf-8')


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--entrada', type=Path, required=True)
    ap.add_argument('--saida', type=Path, required=True)
    ap.add_argument('--modo', choices=['hipotese', 'bruto'], default='hipotese')
    ap.add_argument('--tolerancias', type=Path)
    ap.add_argument('--datum', type=Path)
    args = ap.parse_args()
    try:
        saida = external(args.saida)
        if saida.exists() and any(saida.iterdir()):
            raise ValueError('Escolha pasta de saída nova/vazia')
        saida.mkdir(parents=True, exist_ok=True)
        resumo = rodar(args, saida)
        plano(saida, *resumir(saida), resumo)
    except (ValueError, OSError, KeyError) as exc:
        ap.exit(1, 'Não concluído: ' + str(exc) + '\n')
    print(resumo)
    print(saida / 'Plano_de_aplicacao.md')


if __name__ == '__main__':
    main()
