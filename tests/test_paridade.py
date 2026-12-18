"""A versao do navegador (web/src/lib/campos.ts) extrai igual ao Python.

Roda os mesmos textos, incluindo os casos de borda, nas duas versoes.
Precisa do Node 22.18+ (que roda TypeScript direto); sem ele, pula.
"""
import json
import shutil
import subprocess
from pathlib import Path

import pytest

from conftest import CONTRATO
from fields import extrair_campos

BASE = Path(__file__).resolve().parent.parent
TEXTOS = [
    CONTRATO,
    CONTRATO.replace("R$ 1800,00", "R$ 12.500,00"),
    CONTRATO.replace("Av. Paulista, 1092", "Quadra 12. Lote 3"),
    CONTRATO.replace("4. REAJUSTE: anual, pelo indice IGP-M.\n", ""),
    CONTRATO.lower(),
    "",
]


def _node_roda_ts():
    if not shutil.which("node"):
        return False
    v = subprocess.run(["node", "-p", "process.versions.node"], capture_output=True, text=True).stdout
    maior, menor, *_ = (int(x) for x in v.strip().split("."))
    return (maior, menor) >= (22, 18)


@pytest.mark.skipif(not _node_roda_ts(), reason="precisa do Node 22.18+")
def test_typescript_extrai_igual_ao_python():
    script = (
        "import { extrairCampos } from './web/src/lib/campos.ts';"
        "const textos = JSON.parse(process.argv[1]);"
        "console.log(JSON.stringify(textos.map((t) => extrairCampos(t))));"
    )
    saida = subprocess.run(
        ["node", "--input-type=module", "-e", script, json.dumps(TEXTOS)],
        cwd=BASE, capture_output=True, text=True, check=True,
    ).stdout
    assert json.loads(saida) == [extrair_campos(t) for t in TEXTOS]
