# MEDIDAS: nao se aplica - teste com fixture ficticia
"""Teste do comando unico aplicar_medidas.py com a fixture fictícia."""
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / 'ferramentas/estudos/aplicar_medidas.py'
FIXTURE = ROOT / 'ferramentas/estudos/testes/Medidas_ficticias.csv'


def run(saida):
    return subprocess.run([sys.executable, '-B', str(SCRIPT), '--entrada', str(FIXTURE), '--saida', str(saida)],
                          capture_output=True, text=True, encoding='utf-8', errors='replace')


with tempfile.TemporaryDirectory() as tmp:
    saida = Path(tmp) / 'nova'
    done = run(saida)
    assert done.returncode == 0, done.stderr
    plano = (saida / 'Plano_de_aplicacao.md').read_text(encoding='utf-8')
    assert 'PD-QUA' in plano and 'Ordem de aplicação' in plano and 'aprovado-por' in plano
    assert (saida / 'Relatorios/Impactos_medidas.csv').exists()
    assert run(saida).returncode != 0, 'pasta já usada deve ser recusada'
assert run(ROOT / 'x_saida_teste').returncode != 0, 'saída dentro do repositório deve ser recusada'
assert not (ROOT / 'x_saida_teste').exists()
print('ok')
