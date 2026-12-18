"""Os PDFs de exemplo, lidos de verdade, batem com samples/expected."""
import json
from pathlib import Path

import pytest

pytest.importorskip("pdfplumber")
from extract import extrair_texto  # noqa: E402
from fields import extrair_campos  # noqa: E402

BASE = Path(__file__).resolve().parent.parent
PDFS = sorted((BASE / "samples" / "contracts").glob("*.pdf"))


@pytest.mark.parametrize("pdf", PDFS, ids=lambda p: p.name)
def test_pdf_bate_com_o_gabarito(pdf):
    esperado = json.loads((BASE / "samples" / "expected" / f"{pdf.stem}.json").read_text("utf-8"))
    r = extrair_campos(extrair_texto(pdf))
    assert r["campos"] == {k: str(esperado[k]) for k in r["campos"]}
    assert r["confianca"] == 1.0


def test_existem_exemplos():
    assert len(PDFS) >= 8
